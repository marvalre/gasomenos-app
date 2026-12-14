#!/usr/bin/env python3
"""One-time: .cache/mexico.json -> data/municipios.json (simplified, 4 decimals, bbox per municipio).

Loads the 172 MB GeoJSON once, simplifies each ring with Douglas-Peucker, and measures how many
real stations (from .cache/places.xml) change municipio versus the full-resolution file.

Output format (compact):
  {"tolerance": t, "municipios": [{"cvegeo","cve_ent","cve_mun","nombre","estado","bbox":[x0,y0,x1,y1],
    "polys": [[ring, hole, ...], ...]}]}   with each ring a flat list [x0,y0,x1,y1,...] (lon, lat).
"""
import argparse
import json
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def polys_of(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    return geom["coordinates"]


def assign_full(features_bbox, x, y):
    for idx, (bb, polys) in enumerate(features_bbox):
        if bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3] and geo.multipolygon_contains(polys, x, y):
            return idx
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(ROOT, ".cache/mexico.json"))
    ap.add_argument("--places", default=os.path.join(ROOT, ".cache/places.xml"))
    ap.add_argument("--out", default=os.path.join(ROOT, "data/municipios.json"))
    ap.add_argument("--tol", type=float, default=0.0004, help="Douglas-Peucker tolerance in degrees")
    a = ap.parse_args()

    with open(a.src, encoding="utf-8") as f:
        data = json.load(f)
    feats = data["features"]
    print(f"features: {len(feats)}")

    full = []   # (bbox, polys of pair-lists) for the accuracy measurement
    out = []
    for ft in feats:
        p = ft["properties"]
        polys_full = polys_of(ft["geometry"])
        flat_full = [[[(c[0], c[1]) for c in ring] for ring in poly] for poly in polys_full]
        xs = [c[0] for poly in flat_full for ring in poly[:1] for c in ring]
        ys = [c[1] for poly in flat_full for ring in poly[:1] for c in ring]
        full.append(([min(xs), min(ys), max(xs), max(ys)], flat_full))

        polys = []
        for poly in flat_full:
            rings = []
            for k, ring in enumerate(poly):
                s = geo.simplify_ring(ring, a.tol)
                if s is None:
                    if k == 0:
                        rings = []
                        break
                    continue
                flat = []
                prev = None
                for x, y in s:
                    q = (round(x, 4), round(y, 4))
                    if q != prev:
                        flat.extend(q)
                    prev = q
                if len(flat) < 8:      # fewer than 4 points
                    if k == 0:
                        rings = []
                        break
                    continue
                rings.append(flat)
            if rings:
                polys.append(rings)
        if not polys:   # keep the biggest original outer ring unsimplified-but-rounded
            ring = max((poly[0] for poly in flat_full), key=len)
            polys = [[[round(v, 4) for c in ring for v in c]]]
        outer_rings = [pl[0] for pl in polys]
        out.append({
            "cvegeo": p["CVEGEO"], "cve_ent": p["CVE_ENT"], "cve_mun": p["CVE_MUN"],
            "nombre": p["NOMGEO"], "estado": p["NOM_ENT"],
            "bbox": [round(v, 4) for v in geo.bbox_of_rings(outer_rings)],
            "polys": polys,
        })

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"tolerance_deg": a.tol, "municipios": out}, f, ensure_ascii=False, separators=(",", ":"))
    size = os.path.getsize(a.out)
    print(f"wrote {a.out}: {size/1e6:.2f} MB")

    # accuracy: how many stations land in a different municipio than with the full file
    if os.path.exists(a.places):
        simp = [(m["bbox"], m["polys"]) for m in out]
        total = diff = only_full = only_simp = 0
        for pl in ET.parse(a.places).getroot():
            try:
                x = float(pl.find("location/x").text)
                y = float(pl.find("location/y").text)
            except (AttributeError, TypeError, ValueError):
                continue
            total += 1
            i_full = assign_full(full, x, y)
            i_simp = assign_full(simp, x, y)
            if i_full != i_simp:
                diff += 1
                if i_simp is None: only_full += 1
                elif i_full is None: only_simp += 1
        print(f"stations: {total}  differ vs full file: {diff} ({100*diff/total:.3f}%)  "
              f"(inside full only: {only_full}, inside simplified only: {only_simp})")
        print("note: stations left outside by the simplified file are recovered by the 2 km nearest-polygon rule in build.py")


if __name__ == "__main__":
    main()
