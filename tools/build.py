#!/usr/bin/env python3
"""Gas o Menos static site generator.

  python tools/build.py --out _site                      # downloads CRE data
  python tools/build.py --places P --prices P --out _site [--base-url URL] [--date YYYY-MM-DD]
"""
import argparse
import datetime
import html
import json
import os
import shutil
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import copy_es as C  # noqa: E402
import geo  # noqa: E402
import names  # noqa: E402
import stats  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BASE = "https://marvalre.github.io/gasomenos-app"
PLACES_URL = "https://publicacionexterna.azurewebsites.net/publicaciones/places"
PRICES_URL = "https://publicacionexterna.azurewebsites.net/publicaciones/prices"
PRICE_MIN, PRICE_MAX = 10.0, 40.0     # pesos/L; anything else in the CRE feed is a typo (0.01, 99...)
MEDIAN_LOW, MEDIAN_HIGH = 0.7, 1.5   # of the national median of each fuel
NEAR_KM = 2.0
FUELS = C.FUEL_ORDER

# ------------------------------------------------------------------ input

def fetch(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "gasomenos-site-builder"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return dest


def parse_places(path):
    """place_id -> (raw name, lon, lat). Places without usable coordinates are skipped (counted)."""
    out, no_coords = {}, 0
    for pl in ET.parse(path).getroot():
        pid = pl.get("place_id")
        try:
            lon = float(pl.find("location/x").text)
            lat = float(pl.find("location/y").text)
        except (AttributeError, TypeError, ValueError):
            no_coords += 1
            continue
        name = (pl.findtext("name") or "").strip()
        out.setdefault(pid, (name, lon, lat))
    return out, no_coords


def parse_prices(path):
    """place_id -> {fuel: price}. A place can appear several times; entries are merged."""
    out, dropped = defaultdict(dict), 0
    for pl in ET.parse(path).getroot():
        pid = pl.get("place_id")
        for gp in pl.findall("gas_price"):
            t = gp.get("type")
            try:
                v = float(gp.text)
            except (TypeError, ValueError):
                dropped += 1
                continue
            if t not in FUELS or not (PRICE_MIN <= v <= PRICE_MAX):
                dropped += 1
                continue
            out[pid][t] = v
    # data-derived sanity band: typos far from the fuel's national median are dropped too
    med = {}
    for f in FUELS:
        vals = sorted(p[f] for p in out.values() if f in p)
        if vals:
            med[f] = vals[len(vals) // 2]
    for pid in list(out):
        for f in list(out[pid]):
            if not (MEDIAN_LOW * med[f] <= out[pid][f] <= MEDIAN_HIGH * med[f]):
                del out[pid][f]
                dropped += 1
        if not out[pid]:
            del out[pid]
    return dict(out), dropped


# ------------------------------------------------------------------ geography

class Boundaries:
    def __init__(self, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        self.munis = data["municipios"]
        self.cell = 0.25
        self.grid = defaultdict(list)
        self.pbox = []
        pad = 0.03
        for i, m in enumerate(self.munis):
            boxes = []
            for poly in m["polys"]:
                xs = poly[0][0::2]
                ys = poly[0][1::2]
                boxes.append((min(xs), min(ys), max(xs), max(ys)))
            self.pbox.append(boxes)
            x0, y0, x1, y1 = m["bbox"]
            for cx in range(int((x0 - pad) // self.cell), int((x1 + pad) // self.cell) + 1):
                for cy in range(int((y0 - pad) // self.cell), int((y1 + pad) // self.cell) + 1):
                    self.grid[(cx, cy)].append(i)

    def candidates(self, lon, lat):
        return self.grid.get((int(lon // self.cell), int(lat // self.cell)), ())

    def locate(self, lon, lat):
        """-> (index, method) with method 'inside' | 'near', or (None, None)."""
        cands = self.candidates(lon, lat)
        for i in cands:
            x0, y0, x1, y1 = self.munis[i]["bbox"]
            if not (x0 <= lon <= x1 and y0 <= lat <= y1):
                continue
            for k, poly in enumerate(self.munis[i]["polys"]):
                bx = self.pbox[i][k]
                if bx[0] <= lon <= bx[2] and bx[1] <= lat <= bx[3] and geo.polygon_contains(poly, lon, lat):
                    return i, "inside"
        best, bi = NEAR_KM, None
        for i in cands:
            for poly in self.munis[i]["polys"]:
                d = geo.ring_distance_km(poly[0], lat, lon)
                if d <= best:
                    best, bi = d, i
        return (bi, "near") if bi is not None else (None, None)


def centroid(m):
    """Centroid of the municipio's largest outer ring (shoelace); bbox center as fallback."""
    ring = max((p[0] for p in m["polys"]), key=len)
    a = cx = cy = 0.0
    n = len(ring) // 2
    for i in range(n - 1):
        x0, y0, x1, y1 = ring[2 * i], ring[2 * i + 1], ring[2 * i + 2], ring[2 * i + 3]
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    if abs(a) < 1e-12:
        b = m["bbox"]
        return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return cx / (3 * a), cy / (3 * a)


# ------------------------------------------------------------------ formatting

def money(v):
    return f"${v:.2f}"


def money_k(v):
    """Money with thousands separator, for tank totals ($1,066.31)."""
    return f"${v:,.2f}"


def r2(v):
    return round(v + 1e-9, 2)


def fmt_date(d):
    return f"{d.day} {C.MONTHS[d.month - 1]} {d.year}"


def e(s):
    return html.escape(str(s), quote=True)


def maps_dir(lat, lon):
    return f"https://www.google.com/maps/dir/?api=1&amp;destination={lat:.6f},{lon:.6f}"


# ------------------------------------------------------------------ html pieces

ICONS = (
    '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
    '<path id="i-go" d="M5 12h14m-6-6 6 6-6 6"/><path id="i-rt" d="M3 10 21 3l-7 18-3-8z"/></defs></svg>'
)
GO = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-go"/></svg>'
ROUTE = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-rt"/></svg>'
PIN = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" '
       'stroke-linecap="round" stroke-linejoin="round"><path d="M20 10q0 5-8 12Q4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0"/></svg>')
APPLE = ('<svg aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M17.2.7c.2 2.8-2.2 5.4-4.9 5.2-.3-2.6 2.3-5 '
         '4.9-5.2ZM21.6 17c-.6 2.1-3 6.4-5.2 6.3-1.4 0-2.2-.9-4-.9s-2.7 1-4 .9C5 23 1.8 15.7 2.7 11.5c.8-4.2 4.6-6.2 7.7-5.1 '
         '2.7 1.1 2.5.4 5-.2 2.2-.5 4.6.3 5.9 2.2-4 2.3-3.4 7.1.3 8.6Z"/></svg>')
BENEFIT_ICONS = [
    "M3 5h18v14H3zM3 9h18M7 14h4M2 22 22 2",
    "M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 7 0 0 1 16 0",
    "M12 2 3.5 5v6Q4 18 12 22q8-4 8.5-11V5zM8 12l3 3 5-6",
]
SEG = 'd="M0 3 3 0H23L26 3 23 6H3Z"'
SEG_T = ["translate(3 0) rotate(0)", "translate(32 2) rotate(90)", "translate(32 32) rotate(90)",
         "translate(3 56) rotate(0)", "translate(6 32) rotate(90)", "translate(6 2) rotate(90)",
         "translate(3 28) rotate(0)"]
MASKS = [63, 6, 91, 79, 102, 109, 125, 7, 127, 111]


def led(price):
    """7-segment price display, same geometry as the approved design. price like '22.19'."""
    digits = price.replace(".", "")
    xs = [25, 62, 107, 144]
    parts = [f'<svg class="led" viewBox="0 0 181 64" role="img" aria-label="${price}"><text x="0" y="46" font-size="38" fill="currentColor">$</text>']
    for x, d in zip(xs, digits):
        mask = MASKS[int(d)]
        parts.append(f'<g transform="translate({x},1)">')
        for i, t in enumerate(SEG_T):
            op = "" if mask & (1 << i) else ' opacity=".075"'
            parts.append(f'<path{op} transform="{t}" {SEG}/>')
        parts.append("</g>")
    parts.append('<circle cx="100" cy="59" r="3.4" fill="currentColor"/></svg>')
    return "".join(parts)


def totem(cap, rows):
    """rows: list of (fuel label, price float, avg float or None)."""
    out = [f'<div class="pylon"><div class="sign"><div class="cap">{PIN}{e(cap)} <span>{C.CAP_UNIT}</span></div>']
    for label, price, avg in rows:
        small = f"<small>{C.AVG_SHORT.format(price=money(avg))}</small>" if avg is not None else ""
        out.append(f'<div class="row"><div>{e(label)}{small}</div>{led(f"{price:.2f}")}</div>')
    out.append("</div></div>")
    return "".join(out)


class Page:
    """One output page: path segments, head metadata, body html, json-ld."""

    def __init__(self, segs, title, desc, body, ld):
        self.segs, self.title, self.desc, self.body, self.ld = segs, title, desc, body, ld

    def url_path(self):
        return "/".join(self.segs) + "/" if self.segs else ""


def rel(from_segs, to_segs):
    up = "../" * len(from_segs)
    return up + ("/".join(to_segs) + "/" if to_segs else "")


def header(depth_segs, home):
    up = "../" * len(depth_segs)
    target = "#estados" if home else rel(depth_segs, ["gasolina"])
    return (f'<header class="wrap"><a class="brand" href="{up or "./"}"><img src="{up}icon.png" alt="">{C.APP_NAME}</a>'
            f'<a href="{target}">{C.NAV_STATES} {GO}</a></header>')


def download_btn():
    return (f'<a class="download" href="{C.APP_URL}">{APPLE}<span>{C.DOWNLOAD_SMALL}<strong>{C.DOWNLOAD_BIG}</strong></span></a>')


def cta():
    return (f'<aside class="cta"><div><h2>{C.CTA_TITLE}</h2><p>{C.CTA_TEXT}</p></div>{download_btn()}</aside>')


def links_grid(items):
    """items: list of (href, text)."""
    return '<div class="links">' + "".join(f'<a href="{h}">{e(t)}{GO}</a>' for h, t in items) + "</div>"


def breadcrumb(segs, crumbs):
    """crumbs: list of (label, to_segs or None for current)."""
    parts = []
    for label, to in crumbs:
        parts.append(f'<a href="{rel(segs, to)}">{e(label)}</a>' if to is not None else f"<b>{e(label)}</b>")
    return f'<nav class="crumb" aria-label="{C.BREADCRUMB_LABEL}">' + " &gt; ".join(parts) + "</nav>"


def table(aria, cols, rows, fx_cols=()):
    """cols: header labels; rows: list of lists of html cells (first is th)."""
    th = "".join(
        f'<th class="fx">{e(c)}</th>' if i in fx_cols else f"<th>{e(c)}</th>" for i, c in enumerate(cols))
    body = []
    for r in rows:
        cells = [f'<th scope="row">{r[0]}</th>']
        for i, c in enumerate(r[1:], 1):
            cells.append(f'<td class="fx">{c}</td>' if i in fx_cols else f"<td>{c}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return (f'<div class="tablebox"><table aria-label="{e(aria)}"><thead><tr>{th}</tr></thead><tbody>'
            + "".join(body) + "</tbody></table></div>")


def faq_html(items):
    return "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)


def jsonld(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def breadcrumb_ld(base, crumbs):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": name, "item": f"{base}/{('/'.join(segs) + '/') if segs else ''}"}
        for i, (name, segs) in enumerate(crumbs)]}


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def fit(templates, limit, **kw):
    """First candidate that fits in `limit` chars; otherwise the shortest, cut at a word boundary."""
    out = [x.format(**kw) for x in (templates if isinstance(templates, list) else [templates])]
    for o in out:
        if len(o) <= limit:
            return o
    o = min(out, key=len)
    return o[: limit - 1].rsplit(" ", 1)[0].rstrip(",:;") + "…"


def footer(segs):
    links = [(C.FOOT_GUIDES, ["guias"])] + [(f"{C.FUEL_NAMES[f]}", ["gasolina", C.FUEL_PAGES[f]["slug"]]) for f in FUELS]
    return (f'<footer class="wrap sitefoot"><nav aria-label="{C.FOOT_LABEL}">'
            + "".join(f'<a href="{rel(segs, to)}">{e(t)}</a>' for t, to in links) + "</nav></footer>")


def render_page(page, base, date_str):
    up = "../" * len(page.segs)
    canon = f"{base}/{page.url_path()}"
    t, d = e(page.title), e(page.desc)
    ld = "".join(f'<script type="application/ld+json">{jsonld(o)}</script>' for o in page.ld)
    return (
        f'<!doctype html>\n<html lang="{C.LOCALE}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{t}</title><meta name="description" content="{d}">'
        f'<link rel="canonical" href="{canon}">'
        f'<meta name="apple-itunes-app" content="app-id={C.APP_ID}">'
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="{C.APP_NAME}">'
        f'<meta property="og:locale" content="es_MX"><meta property="og:title" content="{t}">'
        f'<meta property="og:description" content="{d}"><meta property="og:url" content="{canon}">'
        f'<meta property="og:image" content="{base}/icon.png"><meta name="twitter:card" content="summary"><meta name="twitter:title" content="{t}">'
        f'<meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{base}/icon.png">'
        f'<meta name="theme-color" content="#16A34A"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="google-site-verification" content="4Hven0hXmIg3ugmhfgDv0yANQVJO9LT4imRjSr25eqk">'
        f'<link rel="icon" href="{up}icon.png"><link rel="stylesheet" href="{up}assets/site.css">{ld}</head>'
        f'<body>{ICONS}<main>{page.body}</main>{footer(page.segs)}<script src="{up}assets/site.js" defer></script></body></html>\n'
    )


# ------------------------------------------------------------------ model

class Agg:
    """Prices of a set of stations: per fuel min/avg/count."""

    def __init__(self, stations):
        self.stations = stations
        self.n = len(stations)
        self.fuel = {}
        for f in FUELS:
            ps = [s["p"][f] for s in stations if f in s["p"]]
            if ps:
                self.fuel[f] = {"min": min(ps), "avg": sum(ps) / len(ps), "max": max(ps), "n": len(ps), "prices": ps}

    def main_fuel(self):
        for f in FUELS:
            if f in self.fuel:
                return f
        return None


def cheapest(stations, fuel, k):
    c = [s for s in stations if fuel in s["p"]]
    c.sort(key=lambda s: (s["p"][fuel], s["name"]))
    return c[:k]


def totem_rows(agg, with_avg=True):
    return [(C.FUEL_NAMES[f], agg.fuel[f]["min"], agg.fuel[f]["avg"] if with_avg else None) for f in FUELS if f in agg.fuel]


def duplicate_hints(stations, fuel):
    """Short gray hint for rows whose cleaned name repeats in the same table."""
    groups = defaultdict(list)
    for s in stations:
        groups[s["name"]].append(s)
    hints = {}
    for grp in groups.values():
        if len(grp) < 2:
            continue
        raws = [" ".join(g["raw"].split()) for g in grp]
        if len(set(raws)) == len(raws):
            for g, r in zip(grp, raws):
                t = r.title() if r.isupper() else r
                hints[g["id"]] = t if len(t) <= 42 else t[:41].rstrip() + "…"
        else:
            order = sorted(grp, key=lambda g: (g["p"][fuel], int(g["id"]) if g["id"].isdigit() else 0, g["id"]))
            for n, g in enumerate(order, 1):
                hints[g["id"]] = C.DUP_HINT.format(n=n)
    return hints


def station_rows(stations, fuel, thresholds, segs, show_muni=False, label_key="muni_name"):
    rows = []
    hints = duplicate_hints(stations, fuel)
    for rank, s in enumerate(stations, 1):
        price = s["p"][fuel]
        cell = money(price)
        if thresholds is not None:
            tier = thresholds.tier(price)
            if tier == stats.MID:
                cell = f'<span class="near">{cell}</span>'
            elif tier == stats.EXPENSIVE:
                cell = f'<span class="above">{cell}</span>'
        name = e(s["name"])
        bits = ([s[label_key]] if show_muni else []) + ([hints[s["id"]]] if s["id"] in hints else [])
        small = f"<small>{e(' · '.join(bits))}</small>" if bits else ""
        link = (f'<a aria-label="{e(C.HOW_TO_GET_ARIA.format(name=s["name"]))}" href="{maps_dir(s["lat"], s["lon"])}">'
                f'{ROUTE}{C.HOW_TO_GET}</a>')
        row = [f'<span>{rank:02d}</span>{name}{small}', cell]
        if not show_muni:
            for other in FUELS:
                if other != fuel:
                    row.append(money(s["p"][other]) if other in s["p"] else C.NO_DATA)
        row.append(link)
        rows.append(row)
    return rows



# ------------------------------------------------------------------ fuel and guide pages

def fuel_paths():
    return {f: ["gasolina", C.FUEL_PAGES[f]["slug"]] for f in FUELS}


def guide_paths():
    return {k: ["guias", C.GUIDES[k]["slug"]] for k in C.GUIDE_ORDER}


def fuel_links(segs):
    return links_grid([(rel(segs, p), C.FUEL_PAGES[f]["label"]) for f, p in fuel_paths().items()])


def guide_links(segs):
    return links_grid([(rel(segs, p), C.GUIDES[k]["short"]) for k, p in guide_paths().items()])


def cross_links(segs, with_fuels=True):
    items = []
    if with_fuels:
        items += [(rel(segs, p), f"{C.FUEL_PAGES[f]['label']}") for f, p in fuel_paths().items()]
    items += [(rel(segs, p), C.GUIDES[k]["short"]) for k, p in guide_paths().items()]
    return links_grid(items)


def build_fuel_pages(base, date, nat_agg, state_agg, state_name, state_slug, ents):
    pages = []
    for fuel in FUELS:
        fp = C.FUEL_PAGES[fuel]
        segs = fuel_paths()[fuel]
        fa = nat_agg.fuel[fuel]
        names_kw = {"art": fp["art"], "Art": fp["Art"], "noun": fp["noun"], "cheap": fp["cheap"]}
        srows = sorted((state_agg[x].fuel[fuel]["avg"], state_agg[x].fuel[fuel]["min"], x)
                       for x in ents if fuel in state_agg[x].fuel)
        trs = [[f'<span>{n:02d}</span>{e(state_name[x][0])}', money(a), money(m),
                f'<a aria-label="{e(C.SEE_STATE)} {e(state_name[x][0])}" href="{rel(segs, ["gasolina", state_slug[x]])}">{ROUTE}{C.SEE_STATE}</a>']
               for n, (a, m, x) in enumerate(srows, 1)]
        top = cheapest(nat_agg.stations, fuel, 10)
        mn, av = money(fa["min"]), money(fa["avg"])
        save = r2(fa["avg"]) - r2(fa["min"])
        faq = [
            (C.FUEL_FAQ_PRICE_Q.format(**names_kw), C.FUEL_FAQ_PRICE_A.format(avg=av, min=mn, n=fa["n"], noun=fp["noun"])),
            (C.FUEL_FAQ_STATE_Q.format(**names_kw),
             C.FUEL_FAQ_STATE_A.format(state=state_name[srows[0][2]][0], low=money(srows[0][0]),
                                       state_hi=state_name[srows[-1][2]][0], high=money(srows[-1][0]))),
            (C.FUEL_FAQ_SAVE_Q, C.FUEL_FAQ_SAVE_A["saves" if save >= 0.005 else "none"].format(
                min=mn, avg=av, diff=money(save), total=f"${round(save * 40):d}")),
            (C.FAQ_SOURCE_Q, C.FAQ_SOURCE_A),
        ]
        crumbs = [(C.NAV_HOME, []), ("Gasolina", ["gasolina"]), (fp["crumb"], segs)]
        cols = [C.STATION_HEADER, C.PRICE_PER_L.format(fuel=C.FUEL_NAMES[fuel]), C.ROUTE_HEADER]
        body = (
            f'<section>{header(segs, False)}<div class="wrap">'
            f'{breadcrumb(segs, [(l, (s if l != fp["crumb"] else None)) for l, s in crumbs])}'
            f'<div class="intro"><div><h1>{fp["h1"]}</h1>'
            f'<p><i class="live" aria-hidden="true"></i>{C.UPDATED.format(date=fmt_date(date))}</p>'
            f'<p>{e(C.FUEL_SUB.format(n=fa["n"], noun=fp["noun"]))}</p>'
            f'<strong class="compare">{C.FUEL_COMPARE.format(min=mn, avg=av, **names_kw)}</strong></div>'
            f'{totem(C.NATIONAL_NAME, [(C.FUEL_NAMES[fuel], fa["min"], fa["avg"])])}</div>'
            f'<section><h2>{e(C.FUEL_TABLE_H2.format(**names_kw))}</h2>{table(C.FUEL_TABLE_ARIA.format(**names_kw), C.FUEL_TABLE_COLS, trs)}'
            f'<p class="note">{C.DISCLAIMER}</p></section>'
            f'<section class="block"><h2>{e(C.FUEL_TOP_H2.format(**names_kw))}</h2>'
            f'{table(C.FUEL_TOP_ARIA.format(**names_kw), cols, station_rows(top, fuel, None, segs, show_muni=True, label_key="muni_state"))}'
            f'<p class="note">{C.DISCLAIMER}</p></section>'
            f'<section class="block"><h2>{C.MUNI_FAQ_H2}</h2>{faq_html(faq)}</section>'
            f'<section class="block"><h2>{C.FUEL_OTHERS_H2}</h2>{cross_links(segs)}</section>'
            f'{cta()}</div></section>'
        )
        title = fit(fp["title"], C.TITLE_MAX)
        desc = fit(C.FUEL_DESC, C.DESC_MAX, min=mn, avg=av, **names_kw)
        pages.append(Page(segs, title, desc, body, [breadcrumb_ld(base, crumbs), faq_ld(faq)]))
    return pages


def build_guide_pages(base, date, nat_agg, n_dropped):
    pages = []
    reg, prem, die = (nat_agg.fuel[f] for f in FUELS)
    save_l = r2(reg["avg"]) - r2(reg["min"])
    gap = r2(prem["avg"]) - r2(reg["avg"])
    rows = [[C.TANK_ROW.format(l=l)] + [money_k(nat_agg.fuel[f]["avg"] * l) for f in FUELS] for l in C.TANK_SIZES]
    kw = {
        "date": fmt_date(date), "reg_min": money(reg["min"]), "reg_avg": money(reg["avg"]),
        "prem_avg": money(prem["avg"]), "die_avg": money(die["avg"]),
        "save_l": money(save_l), "save40": f"${round(save_l * 40):d}",
        "gap": money(abs(gap)), "gap40": f"${round(abs(gap) * 40):d}",
        "reg_min45": money_k(reg["min"] * 45), "reg_avg45": money_k(reg["avg"] * 45),
        "prem_avg45": money_k(prem["avg"] * 45), "die_avg45": money_k(die["avg"] * 45),
        "n": f"{nat_agg.n:,}", "dropped": n_dropped,
        "table": table(C.TANK_TABLE_ARIA, C.TANK_COLS, rows),
    }
    gp = guide_paths()
    for key in C.GUIDE_ORDER:
        g = C.GUIDES[key]
        segs = gp[key]
        k = dict(kw)
        for f, p in fuel_paths().items():
            k["u_" + f] = rel(segs, p)
        k["u_nacional"] = rel(segs, ["gasolina"])
        sections = []
        for h2, paras in g["sections"]:
            out = ""
            for p in paras:
                out += k["table"] if p == "{table}" else f"<p>{p.format(**k)}</p>"
            sections.append(f'<section class="block prose"><h2>{e(h2)}</h2>{out}</section>')
        faq = [(q, a.format(**k)) for q, a in g["faq"]]
        crumbs = [(C.NAV_HOME, []), (C.GUIDES_CRUMB, ["guias"]), (g["short"], segs)]
        body = (
            f'<section>{header(segs, False)}<div class="wrap">'
            f'{breadcrumb(segs, [(l, (s if l != g["short"] else None)) for l, s in crumbs])}'
            f'<div class="intro solo"><div><h1>{g["h1"]}</h1>'
            f'<p><i class="live" aria-hidden="true"></i>{C.UPDATED.format(date=fmt_date(date))}</p>'
            f'<p>{e(g["lead"])}</p></div></div>'
            f'<article>{"".join(sections)}</article>'
            f'<section class="block"><h2>{C.GUIDE_FAQ_H2}</h2>{faq_html(faq)}</section>'
            f'<section class="block"><h2>{C.GUIDES_CRUMB}</h2>{cross_links(segs, with_fuels=False)}</section>'
            f'{cta()}</div></section>'
        )
        pages.append(Page(segs, fit(g["title"], C.TITLE_MAX), fit([g["desc"]], C.DESC_MAX), body,
                          [breadcrumb_ld(base, crumbs), faq_ld(faq)]))
    # index
    segs = ["guias"]
    crumbs = [(C.NAV_HOME, []), (C.GUIDES_CRUMB, segs)]
    items = "".join(
        f'<a href="{rel(segs, gp[k])}"><span><strong>{e(C.GUIDES[k]["short"])}</strong><small>{e(C.GUIDES[k]["blurb"])}</small></span>{GO}</a>'
        for k in C.GUIDE_ORDER)
    body = (
        f'<section>{header(segs, False)}<div class="wrap">'
        f'{breadcrumb(segs, [(l, (s if l != C.GUIDES_CRUMB else None)) for l, s in crumbs])}'
        f'<div class="intro solo"><div><h1>{C.GUIDES_INDEX_H1}</h1><p>{e(C.GUIDES_INDEX_LEAD)}</p></div></div>'
        f'<section class="block"><div class="links guides">{items}</div></section>{cta()}</div></section>'
    )
    pages.append(Page(segs, fit(C.GUIDES_INDEX_TITLE, C.TITLE_MAX), fit([C.GUIDES_INDEX_DESC], C.DESC_MAX), body,
                      [breadcrumb_ld(base, crumbs)]))
    return pages


# ------------------------------------------------------------------ build

def build(places_path, prices_path, out_dir, base, date, boundaries_path):
    base = base.rstrip("/")
    date_str = date.isoformat()
    places, no_coords = parse_places(places_path)
    prices, dropped_prices = parse_prices(prices_path)
    bnd = Boundaries(boundaries_path)

    total = len(places) + no_coords
    stations, inside, near, skipped, unpriced = [], 0, 0, 0, 0
    for pid, (raw, lon, lat) in places.items():
        p = prices.get(pid)
        if not p:
            unpriced += 1
            continue
        i, how = bnd.locate(lon, lat)
        if i is None:
            skipped += 1
            continue
        if how == "inside":
            inside += 1
        else:
            near += 1
        stations.append({"id": pid, "raw": raw, "name": names.clean_name(raw), "lat": lat, "lon": lon, "p": p, "mi": i})
    priced = len(stations) + skipped
    print(f"stations total: {total}  (no coordinates: {no_coords}, without prices: {unpriced})")
    print(f"stations priced: {priced}  assigned: {len(stations)} (inside {inside}, nearest <=2km {near})  skipped: {skipped}")
    print(f"price entries dropped (outside {PRICE_MIN:g}-{PRICE_MAX:g}, outside {MEDIAN_LOW}-{MEDIAN_HIGH}x national median, or invalid): {dropped_prices}")

    # municipios and states
    by_muni = defaultdict(list)
    for s in stations:
        by_muni[s["mi"]].append(s)
    state_name = {}
    for m in bnd.munis:
        state_name[m["cve_ent"]] = C.STATES[m["cve_ent"]]
    state_slug = {k: names.slugify(v[0]) for k, v in state_name.items()}

    muni_slug = {}
    by_state_idx = defaultdict(list)
    for i, m in enumerate(bnd.munis):
        by_state_idx[m["cve_ent"]].append(i)
    for ent, idxs in by_state_idx.items():
        counts = defaultdict(int)
        for i in idxs:
            counts[names.slugify(bnd.munis[i]["nombre"])] += 1
        for i in idxs:
            sl = names.slugify(bnd.munis[i]["nombre"])
            muni_slug[i] = sl if counts[sl] == 1 else f"{sl}-{bnd.munis[i]['cve_mun']}"
    for i, m in enumerate(bnd.munis):
        for s in by_muni.get(i, ()):
            s["muni_name"] = m["nombre"]
            s["muni_state"] = f'{m["nombre"]}, {C.STATES[m["cve_ent"]][1]}'

    muni_agg = {i: Agg(v) for i, v in by_muni.items()}
    state_stations = defaultdict(list)
    for s in stations:
        state_stations[bnd.munis[s["mi"]]["cve_ent"]].append(s)
    state_agg = {k: Agg(v) for k, v in state_stations.items()}
    nat_agg = Agg(stations)
    cent = {i: centroid(bnd.munis[i]) for i in muni_agg}

    pages = []

    def muni_segs(i):
        return ["gasolina", state_slug[bnd.munis[i]["cve_ent"]], muni_slug[i]]

    # ---- municipio pages
    ids = sorted(muni_agg)
    # nearest neighbours by centroid (planar approximation, fine at this scale)
    import math
    for i in ids:
        m = bnd.munis[i]
        ent = m["cve_ent"]
        sname, sshort = state_name[ent]
        agg = muni_agg[i]
        fuel = agg.main_fuel()
        fname = C.FUEL_NAMES[fuel]
        fa = agg.fuel[fuel]
        sa = state_agg[ent].fuel[fuel]
        thr = stats.Thresholds(fa["prices"])
        top = cheapest(agg.stations, fuel, 10)
        segs = muni_segs(i)

        n = fa["n"]
        kind = "one" if agg.n == 1 else ("few" if agg.n < 10 else "many")
        diff = r2(fa["avg"]) - r2(sa["avg"])
        cmp_kind = "same" if abs(diff) < 0.005 else ("cheaper" if diff < 0 else "pricier")
        mn, av = money(fa["min"]), money(fa["avg"])

        # nearby
        cx, cy = cent[i]
        k = math.cos(math.radians(cy))
        near_list = sorted((j for j in ids if j != i),
                           key=lambda j: ((cent[j][0] - cx) * k) ** 2 + (cent[j][1] - cy) ** 2)[:6]
        nearby = []
        for j in near_list:
            label = bnd.munis[j]["nombre"]
            if bnd.munis[j]["cve_ent"] != ent:
                label += f" ({state_name[bnd.munis[j]['cve_ent']][1]})"
            nearby.append((rel(segs, muni_segs(j)), label))

        # faq
        cheapest_station = top[0]
        faq = [
            (C.FAQ_CHEAPEST_Q.format(fuel=fname, muni=m["nombre"]),
             C.FAQ_CHEAPEST_A["one" if n == 1 else "many"].format(station=cheapest_station["name"], min=mn)),
        ]
        save = r2(fa["avg"]) - r2(fa["min"])
        if save >= 0.005:
            faq.append((C.FAQ_SAVE_Q, C.FAQ_SAVE_A["saves"].format(
                min=mn, avg=av, fuel=fname, diff=money(save), total=f"${round(save * 40):d}")))
        else:
            faq.append((C.FAQ_SAVE_Q, C.FAQ_SAVE_A["none"].format(fuel=fname, muni=m["nombre"], min=mn)))
        if n >= 2 and r2(fa["max"]) - r2(fa["min"]) < C.SPREAD_MIN:
            faq.append((C.FAQ_SPREAD_Q.format(muni=m["nombre"]),
                        C.FAQ_SAME_A.format(n=n, muni=m["nombre"], fuel=fname, min=mn)))
        elif n >= 2:
            spread = r2(fa["max"]) - r2(fa["min"])
            faq.append((C.FAQ_SPREAD_Q.format(muni=m["nombre"]),
                        C.FAQ_SPREAD_A["wide" if spread >= C.SPREAD_WIDE_FROM else "narrow"].format(
                            fuel=fname, min=mn, max=money(fa["max"]), diff=money(spread))))
        else:
            parts = ", ".join(f"{C.FUEL_NAMES[f]} {money(agg.fuel[f]['avg'])}" for f in FUELS if f in agg.fuel)
            faq.append((C.FAQ_AVG_Q.format(muni=m["nombre"]), C.FAQ_AVG_A.format(muni=m["nombre"], parts=parts)))
        faq.append((C.FAQ_SOURCE_Q, C.FAQ_SOURCE_A))

        compare = C.MUNI_COMPARE[cmp_kind].format(fuel=fname, min=mn, muni=m["nombre"], state=sname, diff=money(abs(diff)))
        cap = f"{m['nombre']}, {sshort}"
        crumbs = [(C.NAV_HOME, []), (sname, ["gasolina", state_slug[ent]]), (m["nombre"], segs)]
        cols = [C.STATION_HEADER, C.PRICE_PER_L.format(fuel=fname)] + [C.PRICE_PER_L.format(fuel=C.FUEL_NAMES[f]) for f in FUELS if f != fuel] + [C.ROUTE_HEADER]
        fx = set(range(2, len(cols) - 1))
        body = (
            f'<section>{header(segs, False)}<div class="wrap">'
            f'{breadcrumb(segs, [(l, (s if l != m["nombre"] else None)) for l, s in crumbs])}'
            f'<div class="intro"><div><h1>{C.MUNI_H1.format(muni=e(m["nombre"]))}</h1>'
            f'<p><i class="live" aria-hidden="true"></i>{C.UPDATED.format(date=fmt_date(date))}</p>'
            f'<p>{e(C.MUNI_SUB[kind].format(muni=m["nombre"], n=agg.n))}</p>'
            f'<strong class="compare">{compare}</strong></div>{totem(cap, totem_rows(agg))}</div>'
            f'<section><h2>{C.MUNI_TOP_H2[kind]}</h2>'
            f'{table(C.MUNI_TABLE_ARIA.format(fuel=fname, muni=m["nombre"]), cols, station_rows(top, fuel, thr, segs), fx)}'
            f'<div class="legend"><span><i class="below"></i>{C.LEGEND[0]}</span><span><i class="near"></i>{C.LEGEND[1]}</span>'
            f'<span><i class="above"></i>{C.LEGEND[2]}</span></div>'
            f'<p class="note">{C.DISCLAIMER}</p></section>'
            f'<section class="block"><h2>{C.MUNI_NEARBY_H2}</h2>{links_grid(nearby)}</section>'
            f'<section class="block"><h2>{C.MUNI_FAQ_H2}</h2>{faq_html(faq)}</section>'
            f'{cta()}</div></section>'
        )
        title = fit(C.MUNI_TITLE, C.TITLE_MAX, muni=m["nombre"], short=sshort, fuel=fname, min=mn)
        desc = fit(C.MUNI_DESC, C.DESC_MAX, muni=m["nombre"], state=sname, fuel=fname, min=mn, avg=av, n=agg.n)
        pages.append(Page(segs, title, desc, body,
                          [breadcrumb_ld(base, [(l, s) for l, s in crumbs]), faq_ld(faq)]))
    n_muni_pages = len(pages)

    # ---- state pages
    ents = sorted(state_name)
    for ent in ents:
        if ent not in state_agg:
            print(f"warning: state {state_name[ent][0]} has no priced stations; no page")
    ents = [x for x in ents if x in state_agg]
    for ent in ents:
        sname, sshort = state_name[ent]
        agg = state_agg[ent]
        fuel = agg.main_fuel()
        fname = C.FUEL_NAMES[fuel]
        fa = agg.fuel[fuel]
        na = nat_agg.fuel[fuel]
        segs = ["gasolina", state_slug[ent]]
        mids = [i for i in ids if bnd.munis[i]["cve_ent"] == ent]
        diff = r2(fa["avg"]) - r2(na["avg"])
        cmp_kind = "same" if abs(diff) < 0.005 else ("cheaper" if diff < 0 else "pricier")
        top = cheapest(agg.stations, fuel, 10)
        ranked = []
        for i in mids:
            mf = muni_agg[i].fuel.get(fuel)
            if mf:
                ranked.append((mf["avg"], mf["n"], i))
        pool = [r for r in ranked if r[1] >= 3] or ranked
        pool.sort(key=lambda r: (r[0], bnd.munis[r[2]]["nombre"]))
        cheap_links = [(rel(segs, muni_segs(i)), f"{bnd.munis[i]['nombre']} {money(a)}") for a, _, i in pool[:8]]
        alpha = sorted(mids, key=lambda i: names.slugify(bnd.munis[i]["nombre"]))
        mlist = "".join(
            f'<li><a href="{rel(segs, muni_segs(i))}">{e(bnd.munis[i]["nombre"])}</a>'
            f'<span>{money(muni_agg[i].fuel[fuel]["avg"]) if fuel in muni_agg[i].fuel else C.NO_DATA}</span></li>'
            for i in alpha)
        mn, av = money(fa["min"]), money(fa["avg"])
        cols = [C.STATION_HEADER, C.PRICE_PER_L.format(fuel=fname), C.ROUTE_HEADER]
        crumbs = [(C.NAV_HOME, []), ("Gasolina", ["gasolina"]), (sname, segs)]
        compare = C.STATE_COMPARE[cmp_kind].format(min=mn, state=sname, diff=money(abs(diff)))
        body = (
            f'<section>{header(segs, False)}<div class="wrap">'
            f'{breadcrumb(segs, [(l, (s if l != sname else None)) for l, s in crumbs])}'
            f'<div class="intro"><div><h1>{C.STATE_H1.format(state=e(sname))}</h1>'
            f'<p><i class="live" aria-hidden="true"></i>{C.UPDATED.format(date=fmt_date(date))}</p>'
            f'<p>{e(C.STATE_SUB.format(state=sname, n=agg.n))}</p>'
            f'<strong class="compare">{compare}</strong></div>{totem(sname, totem_rows(agg))}</div>'
            f'<section><h2>{e(C.STATE_TOP_H2.format(state=sname))}</h2>'
            f'{table(C.STATE_TOP_ARIA.format(state=sname), cols, station_rows(top, fuel, None, segs, show_muni=True))}'
            f'<p class="note">{C.DISCLAIMER}</p></section>'
            f'<section class="block"><h2>{C.STATE_CHEAP_MUNI_H2}</h2>{links_grid(cheap_links)}</section>'
            f'<section class="block"><h2>{e(C.STATE_ALL_MUNI_H2.format(state=sname))}</h2>'
            f'<p class="lead">{C.STATE_ALL_MUNI_LEAD.format(n=len(mids))}</p><ul class="mlist">{mlist}</ul></section>'
            f'{cta()}</div></section>'
        )
        title = fit(C.STATE_TITLE, C.TITLE_MAX, state=sname, min=mn)
        desc = fit(C.STATE_DESC, C.DESC_MAX, state=sname, min=mn, avg=av, n=agg.n, m=len(mids))
        faq = [
            (C.FAQ_CHEAPEST_Q.format(fuel=fname, muni=sname),
             C.FAQ_CHEAPEST_A["many"].format(station=f"{top[0]['name']} ({top[0]['muni_name']})", min=mn)),
            (C.FAQ_SOURCE_Q, C.FAQ_SOURCE_A),
        ]
        pages.append(Page(segs, title, desc, body, [breadcrumb_ld(base, crumbs), faq_ld(faq)]))
    n_state_pages = len(ents)

    # ---- national page
    fuel = nat_agg.main_fuel()
    fa = nat_agg.fuel[fuel]
    srows = []
    for ent in ents:
        sa = state_agg[ent].fuel.get(fuel)
        if sa:
            srows.append((sa["avg"], ent))
    srows.sort()
    segs = ["gasolina"]
    trs = [[f'<span>{n:02d}</span>{e(state_name[ent][0])}', money(a),
            f'<a aria-label="{e(C.SEE_STATE)} {e(state_name[ent][0])}" href="{rel(segs, segs + [state_slug[ent]])}">{ROUTE}{C.SEE_STATE}</a>']
           for n, (a, ent) in enumerate(srows, 1)]
    mn, av = money(fa["min"]), money(fa["avg"])
    crumbs = [(C.NAV_HOME, []), ("Gasolina", segs)]
    body = (
        f'<section>{header(segs, False)}<div class="wrap">'
        f'{breadcrumb(segs, [(l, (s if l != "Gasolina" else None)) for l, s in crumbs])}'
        f'<div class="intro"><div><h1>{C.NAT_H1}</h1>'
        f'<p><i class="live" aria-hidden="true"></i>{C.UPDATED.format(date=fmt_date(date))}</p>'
        f'<p>{e(C.NAT_SUB.format(n=nat_agg.n))}</p>'
        f'<strong class="compare">{C.NAT_COMPARE.format(min=mn, avg=av)}</strong></div>{totem(C.NATIONAL_NAME, totem_rows(nat_agg))}</div>'
        f'<section><h2>{C.NAT_TABLE_H2}</h2>{table(C.NAT_TABLE_ARIA, C.NAT_TABLE_COLS, trs)}'
        f'<p class="note">{C.DISCLAIMER}</p></section>'
        f'<section class="block"><h2>{C.NAT_FUELS_H2}</h2>{fuel_links(segs)}</section>'
        f'<section class="block"><h2>{C.NAT_GUIDES_H2}</h2>{guide_links(segs)}</section>{cta()}</div></section>'
    )
    pages.append(Page(segs, fit(C.NAT_TITLE, C.TITLE_MAX, min=mn), fit(C.NAT_DESC, C.DESC_MAX, min=mn, avg=av), body, [breadcrumb_ld(base, crumbs)]))

    # ---- fuel pages and guides (slugs must not collide with state slugs)
    taken = set(state_slug.values())
    for f in FUELS:
        if C.FUEL_PAGES[f]["slug"] in taken:
            raise SystemExit(f"slug collision: {C.FUEL_PAGES[f]['slug']}")
    n_before = len(pages)
    pages += build_fuel_pages(base, date, nat_agg, state_agg, state_name, state_slug, ents)
    pages += build_guide_pages(base, date, nat_agg, dropped_prices)
    n_extra_pages = len(pages) - n_before

    # ---- home: totem = municipio with the lowest average Regular (>= 10 stations with that price)
    cands = [(muni_agg[i].fuel["regular"]["avg"], i) for i in ids
             if "regular" in muni_agg[i].fuel and muni_agg[i].fuel["regular"]["n"] >= 10]
    if cands:
        _, hi = min(cands)
        hm = bnd.munis[hi]
        hagg = muni_agg[hi]
        hcap = f"{hm['nombre']}, {state_name[hm['cve_ent']][1]}"
        hrows = totem_rows(hagg, with_avg=False)
        home_min = money(hagg.fuel["regular"]["min"])
    else:
        hcap, hrows, home_min = C.NATIONAL_NAME, totem_rows(nat_agg, with_avg=False), money(nat_agg.fuel["regular"]["min"])
    state_links = [(rel([], ["gasolina", state_slug[ent]]), state_name[ent][0])
                   for ent in sorted(ents, key=lambda x: names.slugify(state_name[x][0]))]
    body = (
        f'<section>{header([], True)}<div class="wrap"><div class="hero"><div class="copy"><h1>{C.HOME_H1}</h1>'
        f'<p>{C.HOME_LEAD}</p>{download_btn()}</div><div class="visual">{totem(hcap, hrows)}</div></div>'
        f'<div class="benefits">'
        + "".join(f'<div><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" '
                  f'stroke-linecap="round" stroke-linejoin="round"><path d="{d}"/></svg><h2>{e(t)}</h2><p>{e(x)}</p></div>'
                  for d, (t, x) in zip(BENEFIT_ICONS, C.BENEFITS))
        + f'</div><section class="block" id="estados"><h2>{C.HOME_STATES_H2}</h2>{links_grid(state_links)}'
        f'<p class="note"><a href="gasolina/">{C.HOME_NATIONAL_LINK}</a></p></section>'
        f'<section class="block"><h2>{C.HOME_FUELS_H2}</h2>{fuel_links([])}</section>'
        f'<section class="block"><h2>{C.HOME_GUIDES_H2}</h2>{guide_links([])}</section></div></section>'
    )
    pages.append(Page([], fit(C.HOME_TITLE, C.TITLE_MAX, price=money(nat_agg.fuel["regular"]["min"])),
                      fit(C.HOME_DESC, C.DESC_MAX, price=money(nat_agg.fuel["regular"]["min"])), body, [breadcrumb_ld(base, [(C.NAV_HOME, [])])]))

    # ---- write
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(os.path.join(out_dir, "assets"))
    sizes = {}
    for pg in pages:
        d = os.path.join(out_dir, *pg.segs)
        os.makedirs(d, exist_ok=True)
        data = render_page(pg, base, date_str).encode("utf-8")
        with open(os.path.join(d, "index.html"), "wb") as f:
            f.write(data)
        sizes["/".join(pg.segs) or "(home)"] = len(data)
    for name in ("site.css", "site.js"):
        shutil.copy(os.path.join(ROOT, "assets", name), os.path.join(out_dir, "assets", name))
    shutil.copy(os.path.join(ROOT, "icon.png"), os.path.join(out_dir, "icon.png"))
    for name in ("privacidad.html", "soporte.html"):   # visible content untouched; only head metadata is added
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            doc = f.read()
        extra = (f'<meta name="description" content="{e(C.STATIC_DESC[name])}">'
                 f'<link rel="canonical" href="{base}/{name}">'
                 f'<meta name="theme-color" content="#16A34A"><link rel="icon" href="icon.png">')
        doc = doc.replace("</title>", "</title>" + extra, 1)
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(doc)
    urls = [f"{base}/{pg.url_path()}" for pg in pages] + [f"{base}/privacidad.html", f"{base}/soporte.html"]
    urls.sort()
    with open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
        for u in urls:
            f.write(f"<url><loc>{html.escape(u)}</loc><lastmod>{date_str}</lastmod></url>\n")
        f.write("</urlset>\n")
    with open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n")

    total_bytes = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fns in os.walk(out_dir) for fn in fns)
    big = max(sizes.items(), key=lambda kv: kv[1])
    muni_sizes = [v for k, v in sizes.items() if k.count("/") == 2]
    summary = {
        "stations_total": total, "stations_priced": priced, "stations_assigned": len(stations), "stations_skipped": skipped,
        "assigned_inside": inside, "assigned_near": near, "municipio_pages": n_muni_pages, "state_pages": n_state_pages, "extra_pages": n_extra_pages,
        "pages": len(pages), "site_bytes": total_bytes, "largest_page": big, "avg_muni_page_bytes": sum(muni_sizes) // max(1, len(muni_sizes)),
        "over_20kb": sum(1 for v in sizes.values() if v > 20480),
    }
    print(f"municipio pages: {n_muni_pages}  state pages: {n_state_pages}  total pages: {len(pages)}")
    print(f"_site size: {total_bytes/1e6:.2f} MB   largest page: {big[0]} ({big[1]/1024:.1f} KB)   "
          f"avg municipio page: {summary['avg_muni_page_bytes']/1024:.1f} KB   pages over 20 KB: {summary['over_20kb']}")
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--places")
    ap.add_argument("--prices")
    ap.add_argument("--out", default="_site")
    ap.add_argument("--base-url", default=DEFAULT_BASE)
    ap.add_argument("--date", help="build date YYYY-MM-DD (default: today UTC)")
    ap.add_argument("--boundaries", default=os.path.join(ROOT, "data/municipios.json"))
    a = ap.parse_args()
    date = datetime.date.fromisoformat(a.date) if a.date else datetime.datetime.now(datetime.timezone.utc).date()
    tmp = None
    places, prices = a.places, a.prices
    if not places or not prices:
        import tempfile
        tmp = tempfile.mkdtemp()
        places = places or fetch(PLACES_URL, os.path.join(tmp, "places.xml"))
        prices = prices or fetch(PRICES_URL, os.path.join(tmp, "prices.xml"))
    try:
        build(places, prices, a.out, a.base_url, date, a.boundaries)
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
