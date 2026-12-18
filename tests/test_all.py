import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build  # noqa: E402
import geo  # noqa: E402
import names  # noqa: E402
import stats  # noqa: E402


class Slugify(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(names.slugify("Ciudad de México"), "ciudad-de-mexico")
        self.assertEqual(names.slugify("Nuevo León"), "nuevo-leon")
        self.assertEqual(names.slugify("Cañada  Honda"), "canada-honda")
        self.assertEqual(names.slugify("San Pedro (Mixtepec)"), "san-pedro-mixtepec")


class CleanName(unittest.TestCase):
    def test_suffix_and_case(self):
        self.assertEqual(names.clean_name("DIAZ GAS S.A. DE C.V."), "Diaz Gas")
        self.assertEqual(names.clean_name("ESTACION DE SERVICIO LAS AGUILAS, S.A. DE C.V."), "Las Aguilas")
        self.assertEqual(names.clean_name("SERVICIO LA ESTANCIA S DE RL DE CV"), "La Estancia")

    def test_keep_upper_and_connectors(self):
        self.assertEqual(names.clean_name("BP SAPI DE CV"), "BP")
        self.assertEqual(names.clean_name("COMBUSTIBLES DEL NORTE Y SUR SA DE CV"), "Norte y Sur")
        self.assertEqual(names.clean_name("GRUPO MARTIN DE LA CRUZ SA DE CV"), "Martin de la Cruz")

    def test_generic_street_and_empty(self):
        self.assertEqual(names.clean_name("AVENIDA SA DE CV"), "Gasolinera")
        self.assertEqual(names.clean_name("SA DE CV"), "Gasolinera")
        self.assertEqual(names.clean_name("CALLE PEMEX"), "Calle Pemex")

    def test_brand(self):
        self.assertEqual(names.detect_brand("GASOLINERA TOTAL SA"), "Total")
        self.assertIsNone(names.detect_brand("TOTAL COMERCIAL"))
        self.assertEqual(names.detect_brand("Oxxo Gas Norte"), "OXXO Gas")


SQUARE = [0, 0, 10, 0, 10, 10, 0, 10, 0, 0]
HOLE = [4, 4, 6, 4, 6, 6, 4, 6, 4, 4]


class PointInPolygon(unittest.TestCase):
    def test_simple(self):
        self.assertTrue(geo.polygon_contains([SQUARE], 5, 5))
        self.assertFalse(geo.polygon_contains([SQUARE], 11, 5))

    def test_hole(self):
        poly = [SQUARE, HOLE]
        self.assertFalse(geo.polygon_contains(poly, 5, 5))
        self.assertTrue(geo.polygon_contains(poly, 2, 2))

    def test_multipolygon(self):
        other = [20, 20, 30, 20, 30, 30, 20, 30, 20, 20]
        mp = [[SQUARE, HOLE], [other]]
        self.assertTrue(geo.multipolygon_contains(mp, 25, 25))
        self.assertTrue(geo.multipolygon_contains(mp, 1, 9))
        self.assertFalse(geo.multipolygon_contains(mp, 5, 5))   # in the hole
        self.assertFalse(geo.multipolygon_contains(mp, 15, 15))  # between the parts

    def test_simplify_keeps_corners(self):
        ring = [(0, 0), (5, 0.00001), (10, 0), (10, 10), (0, 10), (0, 0)]
        out = geo.simplify_ring(ring, 0.001)
        self.assertEqual(len(out), 5)
        self.assertEqual(out[0], out[-1])


class Tones(unittest.TestCase):
    def test_not_enough(self):
        self.assertEqual(stats.Thresholds([20, 21, 22]).tier(20), stats.MID)

    def test_tiers(self):
        t = stats.Thresholds([20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0])
        self.assertEqual(t.tier(20.0), stats.CHEAP)
        self.assertEqual(t.tier(23.0), stats.MID)
        self.assertEqual(t.tier(27.0), stats.EXPENSIVE)

    def test_ties_need_a_real_gap(self):
        t = stats.Thresholds([22.0, 22.0, 22.0, 22.0, 22.02])
        self.assertEqual(t.tier(22.0), stats.MID)
        self.assertEqual(t.tier(22.02), stats.MID)


class Stats(unittest.TestCase):
    def test_min_avg(self):
        self.assertEqual(stats.min_avg([]), (None, None))
        mn, av = stats.min_avg([22.0, 23.0, 24.5])
        self.assertEqual(mn, 22.0)
        self.assertAlmostEqual(av, 23.1666667, places=5)

    def test_agg(self):
        a = build.Agg([{"p": {"regular": 20.0}}, {"p": {"regular": 22.0, "diesel": 25.0}}])
        self.assertEqual(a.fuel["regular"]["min"], 20.0)
        self.assertEqual(a.fuel["regular"]["avg"], 21.0)
        self.assertEqual(a.fuel["diesel"]["n"], 1)
        self.assertEqual(a.main_fuel(), "regular")


def square(cx, cy, h=0.5):
    return [cx - h, cy - h, cx + h, cy - h, cx + h, cy + h, cx - h, cy + h, cx - h, cy - h]


def fixture_files(d):
    """Two states (01 and 02), four municipios, 20 stations (one outside, one 1 km off the border)."""
    munis = []
    spec = [("01", "001", "Alfa", "Estado Uno", 0, 0), ("01", "002", "Beta", "Estado Uno", 1.2, 0),
            ("02", "001", "Alfa", "Estado Dos", 0, 1.2), ("02", "002", "Gamma", "Estado Dos", 1.2, 1.2)]
    for ent, mun, nm, st, cx, cy in spec:
        ring = square(cx, cy)
        munis.append({"cvegeo": ent + mun, "cve_ent": ent, "cve_mun": mun, "nombre": nm, "estado": st,
                      "bbox": [cx - .5, cy - .5, cx + .5, cy + .5], "polys": [[ring]]})
    with open(os.path.join(d, "mun.json"), "w") as f:
        json.dump({"municipios": munis}, f)
    places, prices = ["<places>"], ["<places>"]
    for i in range(20):
        mi = i % 4
        cx, cy = spec[mi][4], spec[mi][5]
        lon, lat = cx + 0.05 * (i // 4), cy + 0.05 * (i // 4)
        if i == 18:
            lon, lat = 50.0, 50.0                      # outside everything -> skipped
        if i == 19:
            lon, lat = cx + 0.5 + 0.009, cy            # ~1 km outside -> nearest
        places.append(f'<place place_id="{i}"><name>ESTACION {i} S.A. DE C.V.</name><cre_id>x</cre_id>'
                      f'<location><x>{lon}</x><y>{lat}</y></location></place>')
        prices.append(f'<place place_id="{i}"><gas_price type="regular">{22 + i * 0.1:.2f}</gas_price>'
                      f'<gas_price type="premium">{25 + i * 0.1:.2f}</gas_price>'
                      f'<gas_price type="diesel">{26 + i * 0.1:.2f}</gas_price></place>')
    places.append("</places>"); prices.append("</places>")
    open(os.path.join(d, "places.xml"), "w").write("\n".join(places))
    open(os.path.join(d, "prices.xml"), "w").write("\n".join(prices))


class EndToEnd(unittest.TestCase):
    def test_build(self):
        import datetime
        import copy_es
        # the fixture uses fake state codes 01/02, which exist in copy_es.STATES
        with tempfile.TemporaryDirectory() as d:
            fixture_files(d)
            out = os.path.join(d, "site")
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                s = build.build(os.path.join(d, "places.xml"), os.path.join(d, "prices.xml"), out,
                                "https://example.test/base", datetime.date(2026, 12, 14), os.path.join(d, "mun.json"))
            self.assertEqual(s["stations_total"], 20)
            self.assertEqual(s["stations_assigned"], 19)
            self.assertEqual(s["assigned_near"], 1)
            self.assertEqual(s["stations_skipped"], 1)
            self.assertEqual(s["municipio_pages"], 4)
            self.assertEqual(s["state_pages"], 2)
            muni = open(os.path.join(out, "gasolina/aguascalientes/alfa/index.html"), encoding="utf-8").read()
            self.assertTrue(os.path.exists(os.path.join(out, "gasolina/baja-california/alfa/index.html")))  # same name, other state
            self.assertEqual(muni.count("<h1>"), 1)
            self.assertIn('lang="es-MX"', muni)
            self.assertIn('<link rel="canonical" href="https://example.test/base/gasolina/aguascalientes/alfa/">', muni)
            self.assertIn('content="app-id=6845567341"', muni)
            self.assertIn('"@type":"FAQPage"', muni)
            self.assertIn('"@type":"BreadcrumbList"', muni)
            self.assertIn("Actualizado: 14 dic 2026", muni)
            self.assertIn(copy_es.DISCLAIMER, muni)
            self.assertIn("https://www.google.com/maps/dir/?api=1&amp;destination=", muni)
            self.assertNotIn("—", muni)
            self.assertIn("<loc>https://example.test/base/gasolina/aguascalientes/alfa/</loc>", open(os.path.join(out, "sitemap.xml")).read())
            self.assertIn("Sitemap: https://example.test/base/sitemap.xml", open(os.path.join(out, "robots.txt")).read())
            for f in ("index.html", "gasolina/index.html", "privacidad.html", "soporte.html", "icon.png",
                      "assets/site.css", "assets/site.js"):
                self.assertTrue(os.path.exists(os.path.join(out, f)), f)


import contextlib  # noqa: E402
import datetime  # noqa: E402
import io  # noqa: E402
import re  # noqa: E402

NEW_PAGES = ["gasolina/regular", "gasolina/premium", "gasolina/diesel", "guias",
             "guias/como-ahorrar-gasolina", "guias/magna-o-premium",
             "guias/de-donde-salen-los-precios", "guias/cuanto-cuesta-llenar-el-tanque"]
GUIDE_DIRS = NEW_PAGES[4:]


def read(out, seg):
    with open(os.path.join(out, seg, "index.html"), encoding="utf-8") as f:
        return f.read()


def check_page(tc, html, label):
    tc.assertEqual(html.count("<h1>"), 1, label)
    tc.assertNotIn("\u2014", html, label)
    tc.assertNotIn("$0.00", html, label)
    tc.assertIn('rel="canonical"', label and html, label)
    tc.assertIn('property="og:title"', html, label)
    tc.assertIn('"@type":"BreadcrumbList"', html, label)
    tc.assertIn('href="', html)
    title = re.search(r"<title>(.*?)</title>", html).group(1)
    desc = re.search(r'name="description" content="(.*?)"', html).group(1)
    tc.assertLessEqual(len(title), 60, label)
    tc.assertLessEqual(len(desc), 155, label)


class NewPagesFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = cls.tmp.name
        fixture_files(d)
        cls.out = os.path.join(d, "site")
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = build.build(os.path.join(d, "places.xml"), os.path.join(d, "prices.xml"), cls.out,
                                      "https://example.test/base", datetime.date(2026, 12, 14), os.path.join(d, "mun.json"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_count_and_files(self):
        self.assertEqual(self.summary["extra_pages"], 8)
        self.assertEqual(self.summary["pages"], 4 + 2 + 1 + 1 + 8)
        for seg in NEW_PAGES:
            self.assertTrue(os.path.exists(os.path.join(self.out, seg, "index.html")), seg)

    def test_head_and_rules(self):
        titles, descs = set(), set()
        for seg in NEW_PAGES:
            h = read(self.out, seg)
            check_page(self, h, seg)
            self.assertIn(f'<link rel="canonical" href="https://example.test/base/{seg}/">', h)
            titles.add(re.search(r"<title>(.*?)</title>", h).group(1))
            descs.add(re.search(r'name="description" content="(.*?)"', h).group(1))
        self.assertEqual(len(titles), len(NEW_PAGES))
        self.assertEqual(len(descs), len(NEW_PAGES))

    def test_fuel_page_content(self):
        h = read(self.out, "gasolina/premium")
        self.assertIn("Precio de la gasolina Premium hoy en México", h)
        self.assertIn('"@type":"FAQPage"', h)
        self.assertIn("$25.00", h)                       # cheapest premium in the fixture
        self.assertEqual(h.count("destination="), 10)    # 10 cheapest stations with route links
        self.assertIn("Alfa, ", h)                       # municipio, state label
        self.assertEqual(len(re.findall(r'<tr><th scope="row"><span>\d\d</span>', h)), 2 + 10)  # states + top 10
        d = read(self.out, "gasolina/diesel")
        self.assertIn("Precio del diésel hoy en México", d)

    def test_guides(self):
        for seg in GUIDE_DIRS:
            h = read(self.out, seg)
            self.assertIn('"@type":"FAQPage"', h)
            self.assertIn('class="cta"', h)
        t = read(self.out, "guias/cuanto-cuesta-llenar-el-tanque")
        for litres in ("35 litros", "45 litros", "55 litros", "70 litros"):
            self.assertIn(litres, t)
        # 35 L x average Regular of the fixture (19 priced stations, 22.0 + 0.1 * i, i = 0..19 minus the skipped one)
        self.assertEqual(len(re.findall(r"<tr>", t)), 5)
        idx = read(self.out, "guias")
        for seg in GUIDE_DIRS:
            self.assertIn(f'href="../{seg}/"', idx)

    def test_links_and_sitemap(self):
        home, nat = read(self.out, ""), read(self.out, "gasolina")
        for seg in NEW_PAGES[:3] + GUIDE_DIRS:
            self.assertIn(f'href="{seg}/"', home)
            self.assertIn(f'href="../{seg}/"', nat)
        sm = open(os.path.join(self.out, "sitemap.xml"), encoding="utf-8").read()
        for seg in NEW_PAGES:
            self.assertIn(f"<loc>https://example.test/base/{seg}/</loc>", sm)
        # footer link to the guides on every generated page
        for seg in ("", "gasolina", "gasolina/aguascalientes/alfa", "guias/magna-o-premium"):
            h = read(self.out, seg)
            self.assertIn("sitefoot", h)
            self.assertIn("guias/", h.split("sitefoot")[1])

    def test_slug_collision_guard(self):
        import copy_es
        slugs = {copy_es.FUEL_PAGES[f]["slug"] for f in copy_es.FUEL_ORDER}
        states = {names.slugify(v[0]) for v in copy_es.STATES.values()}
        self.assertFalse(slugs & states)
        self.assertNotIn("guias", states)


CACHE = os.path.join(ROOT, ".cache")
HAVE_CACHE = os.path.exists(os.path.join(CACHE, "places.xml")) and os.path.exists(os.path.join(CACHE, "prices.xml"))


@unittest.skipUnless(HAVE_CACHE, "needs .cache/places.xml and prices.xml")
class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = os.path.join(cls.tmp.name, "site")
        with contextlib.redirect_stdout(io.StringIO()):
            cls.summary = build.build(os.path.join(CACHE, "places.xml"), os.path.join(CACHE, "prices.xml"), cls.out,
                                      "https://example.test/base", datetime.date(2026, 12, 14),
                                      os.path.join(ROOT, "data/municipios.json"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_all_pages_rules(self):
        titles, descs, n = {}, {}, 0
        for dp, _, fns in os.walk(self.out):
            if "index.html" not in fns:
                continue
            with open(os.path.join(dp, "index.html"), encoding="utf-8") as fh:
                h = fh.read()
            n += 1
            check_page(self, h, dp)
            t = re.search(r"<title>(.*?)</title>", h).group(1)
            d = re.search(r'name="description" content="(.*?)"', h).group(1)
            self.assertNotIn(t, titles, dp)
            self.assertNotIn(d, descs, dp)
            titles[t], descs[d] = dp, dp
        self.assertEqual(n, self.summary["pages"])
        self.assertEqual(self.summary["extra_pages"], 8)

    def test_fuel_pages(self):
        for f in ("regular", "premium", "diesel"):
            h = read(self.out, f"gasolina/{f}")
            self.assertEqual(len(re.findall(r'<tr><th scope="row"><span>\d\d</span>', h)), 32 + 10)
            self.assertEqual(h.count("destination="), 10)
            self.assertEqual(len(re.findall(r'<details>', h)), 4)

    def test_guide_word_counts(self):
        for seg in GUIDE_DIRS:
            h = read(self.out, seg)
            body = re.search(r"<article>(.*)</article>", h, re.S).group(1) + "".join(re.findall(r"<details>.*?</details>", h, re.S))
            words = len(re.sub(r"<[^>]+>", " ", body).split())
            self.assertTrue(300 <= words <= 600, f"{seg}: {words} words")


if __name__ == "__main__":
    unittest.main()
