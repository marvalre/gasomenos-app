# Task for Sol: Gas o Menos SEO site generator (Phase 1)

## Context
Gas o Menos is a live free iPhone app (App Store id 6845567341, https://apps.apple.com/mx/app/gas-o-menos-gasolina-barata/id6845567341) that shows the cheapest gas near you from Mexico's official CRE open data. This repo (`gasomenos-web`) is its GitHub Pages site, today at https://marvalre.github.io/gasomenos-app/ (a custom domain will come later, so the base URL must be ONE config value).
The iOS app source is at `../Tanqueo/` (read-only for you). Reuse its rules: station display-name cleaning and the green/gray/red price tone thresholds vs average are in `../Tanqueo/Tanqueo/Logic/` (find them; port faithfully to Python).

## Inputs (already downloaded, do NOT use the network)
- `.cache/places.xml`: CRE stations: `<place place_id><name><cre_id><location><x lon><y lat>`.
- `.cache/prices.xml`: CRE prices: `<place place_id><gas_price type="regular|premium|diesel">`.
- `.cache/mexico.json`: 2,475 municipality polygons (Polygon/MultiPolygon), properties CVEGEO, CVE_ENT, CVE_MUN, NOMGEO (municipio), NOM_ENT (estado). 172 MB.
- `docs/design/design-final.html`: the APPROVED design (home + municipality sections, CSS + small JS for the LED price totem). Match it exactly; it is the visual source of truth.

## Build (Python 3 standard library only, no pip installs)
1. `tools/simplify_boundaries.py`: one-time, turns `.cache/mexico.json` into `data/municipios.json` committed to the repo: simplified rings (Douglas-Peucker), coords rounded to 4 decimals, plus bbox per municipio and the properties above. Target < 12 MB. Keep accuracy good enough that station assignment differs from the full file for < 0.5% of stations (measure and print it).
2. `tools/build.py --places P --prices P --out _site [--base-url URL]`: downloads from CRE when paths are not given (URLs: https://publicacionexterna.azurewebsites.net/publicaciones/places and /prices), joins prices to places, assigns each station to a municipio by bbox prefilter + point-in-polygon (stations outside every polygon: nearest polygon within 2 km, else skip and count). Prints counts.
3. Pages generated into `_site/` (output is NOT committed):
   - `/index.html` home (design home section; the totem shows the national cheapest-average municipality or national averages; "Precios por estado" lists ALL 32 states).
   - `/gasolina/index.html` national page: national min/avg per fuel, table of states with avg regular, links.
   - `/gasolina/{estado-slug}/index.html` for 32 states: state min/avg per fuel, 10 cheapest stations in the state, list of all its municipios with stations (with avg regular), cheapest municipios.
   - `/gasolina/{estado-slug}/{municipio-slug}/index.html` for every municipio with >= 1 priced station: exactly the design's municipality section with real data: cheapest + average per fuel (totem), "Las 10 gasolineras más baratas" (regular; show premium/diésel columns on wide screens if it fits the design), tone colors per the app thresholds, "Cómo llegar" links (Google Maps `https://www.google.com/maps/dir/?api=1&destination=LAT,LON`), comparison vs state average, nearby municipios (6 nearest by centroid within the same or neighboring states), FAQ (3-4 Q&As with real numbers), download CTA, "Precios reportados a la CRE. Confírmalo en la bomba.", "Actualizado: <fecha>" in Spanish.
   - Slugs: lowercase, accents removed, ñ->n, spaces->hyphens. Handle duplicate municipio names across states (path includes state anyway).
   - Copy static files unchanged: `privacidad.html`, `soporte.html`, `icon.png` (their URLs must keep working).
   - Shared CSS/JS in `/assets/site.css` and `/assets/site.js` (NOT inlined), so each page stays small (target < 20 KB HTML).
4. SEO on every page: unique `<title>` and meta description with the place and today's cheapest price; canonical using base URL; Open Graph; `<meta name="apple-itunes-app" content="app-id=6845567341">`; JSON-LD BreadcrumbList + FAQPage (municipio/state pages); one h1; `lang="es-MX"`. Also `sitemap.xml` (lastmod = build date) and `robots.txt` pointing to it.
5. All user-facing Spanish strings and sentence templates live in `tools/copy_es.py` (a dict/functions), so a copywriter can edit them later without touching logic. Vary 2-3 sentence templates by data (e.g. cheaper vs pricier than the state) to avoid identical pages.
6. `.github/workflows/build.yml`: daily at 13:00 UTC + manual trigger: checkout, run `python tools/build.py --out _site`, deploy `_site` with `actions/upload-pages-artifact` + `actions/deploy-pages` (permissions pages: write, id-token: write). Do not commit generated pages.
7. Tests in `tests/` (unittest, stdlib): slugify, name cleaning, point-in-polygon (incl. a hole/multipolygon case), tone thresholds, stats (min/avg), and a small end-to-end build on a 20-station fixture.

## Rules
- No em dashes in visible text. No invented numbers; every number comes from the data.
- Keep design's prefers-reduced-motion behavior and the LED totem script (it reads the price from aria-label).
- Run the tests and a full local build with the cached files; print: stations total / priced / assigned / skipped, municipio pages count, state pages count, total _site size, largest page size.
- Commit your work in this repo with clear messages (do not push). Write a short report to `docs/REPORT-SOL-1.md` with the printed numbers, anything you could not do, and decisions you made.
