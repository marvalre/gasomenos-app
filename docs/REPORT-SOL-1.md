# Report SOL-1: Gas o Menos site generator (Phase 1)

Status: DONE (with the notes below). Built with the cached inputs only (no network).

## Numbers (build date 2026-12-14, cached CRE files)
- Stations total in places.xml: 15,055 (5 without coordinates, 1,220 without any valid price)
- Stations priced: 13,830 | assigned: 13,826 (13,820 inside a polygon, 6 by nearest polygon within 2 km) | skipped: 4 (outside every polygon and > 2 km)
- Price entries discarded as typos: 29 (see decisions)
- Pages: 1,544 municipio + 32 state + 1 national + home = 1,578; plus sitemap.xml, robots.txt
- `_site` total: 26.5 MB (all HTML about 25 MB; shared CSS/JS are separate files in `assets/`)
- Municipio page: average 16.2 KB. 19 pages exceed 20 KB: they are state pages (largest: `gasolina/oaxaca/` 30.4 KB) because they list every municipio with a price
- Tests: 15 unittest tests, all pass (`python3 -m unittest discover -s tests`); build takes about 3 s
- `data/municipios.json`: 11.2 MB (target < 12 MB), Douglas-Peucker tolerance 0.0004 deg, 4 decimals. Station assignment differs from the full 172 MB file for 26 of 15,050 stations (0.173%; 6 of those fall outside the simplified polygons and are recovered by the 2 km rule). Tolerance 0.0008 gave 7.4 MB but 0.35%.

## What was built
- `tools/simplify_boundaries.py` (one-time, prints the accuracy measurement), `tools/build.py`, `tools/geo.py`, `tools/names.py` (StationName and Brand ports), `tools/stats.py` (TierThresholds port: p25/median/p75, margin 0.05, needs >= 4 prices), `tools/copy_es.py` (all Spanish strings and templates).
- `assets/site.css` and `assets/site.js`: the approved design's CSS and LED totem script, extracted unchanged (reduced-motion block kept), plus a small appended block for the new elements (stats, municipio list, hidden-on-mobile Premium/Diesel columns, svg sprite helpers).
- `.github/workflows/build.yml`: daily 13:00 UTC + manual, runs tests, builds, `upload-pages-artifact` + `deploy-pages`. The repo's Pages source must be set to "GitHub Actions" in Settings for it to take effect (not done, not possible from here).
- Static files copied unchanged: `privacidad.html`, `soporte.html`, `icon.png`. The repo-root `index.html` (redirect to soporte) is NOT copied; the generated home replaces it.
- Base URL is one value: `--base-url` (default `https://marvalre.github.io/gasomenos-app`). Internal links are relative, so the site works under a subpath or a custom domain; only canonical, og:url, JSON-LD and sitemap use the base URL.

## Decisions
- Price sanity: a CRE price is dropped if outside 10-40 MXN or outside 0.7x-1.5x of that fuel's national median (catches values like 0.01 and Regulars at 13.59 and 15.94). Not invented numbers, just removal of obvious typos. A place can appear several times in prices.xml (one entry per fuel); entries are merged.
- Tone colors (green/gray/red) use the app's thresholds computed over the municipio's prices of the main fuel (not a plain average comparison); with fewer than 4 priced stations every row is gray, same as the app. Green rows have no span (the design's default), gray = `.near`, red = `.above`.
- Main fuel is Regular; if a municipio has no Regular price the first available fuel is used for the table and comparisons.
- Municipio comparison sentence compares the municipio AVERAGE with the state average (the mock's sentence is ambiguous and this one varies naturally: cheaper / pricier / equal). Templates also vary by station count (many / few / one) and by price spread in the FAQ.
- Duplicate municipio names inside a state (e.g. two San Pedro Mixtepec in Oaxaca) get the INEGI municipio code appended to the slug. Same name in different states is fine (state is in the path).
- State display names are shortened in `copy_es.py` (Coahuila, Michoacán, Veracruz, Estado de México).
- Home totem: the municipio with the lowest average Regular among those with >= 10 Regular prices (Juárez, Chih. today), showing its cheapest price per fuel, as in the mock.
- "Cómo llegar" uses `destination=LAT,LON` as the brief says (the mock used the name). Nearby municipios: 6 nearest centroids among municipios with pages, state shown in parentheses when it differs.
- LED totem markup: `fill` moved from each path to CSS (`.led path`) and `opacity="1"` omitted to keep pages small; repeated arrow/route icons use an inline sprite. The script is untouched (note: the provided script does not read aria-label; the label is still set on every LED svg for accessibility).
- Station names are cleaned with a faithful port of the app logic, so some names stay generic or repeat (e.g. several "Martín" in Zapopan); no extra disambiguation was added.

## Not done / concerns
- State pages are 20-30 KB (full municipio list); everything else is under 20 KB.
- GitHub Pages "Source = GitHub Actions" must be enabled by the owner; the custom domain is just a `--base-url` change.
- Only 3 FAQ-style templates per page type; copy review by a copywriter is expected (`tools/copy_es.py`).
- No automated check of the generated HTML against the mock beyond a visual look at Zapopan on a narrow viewport (digits, table, legend all rendered; desktop breakpoint not eyeballed).

## Fix round 1
- Duplicate cleaned names in one table get a gray 12px second line: the CRE legal name if the names differ, else "Estacion N" ordered by price then place_id (copy in `copy_es.DUP_HINT`).
- "Como llegar" icon: the sprite svg lacked a viewBox (that made it look like a chevron); now it is the design's navigation arrow, 14px, green.
- Checked home, national, Jalisco, Oaxaca, CDMX, Zapopan, Guadalajara at 390 and 1280 px: no horizontal overflow, no empty sections, numbers consistent. Found and fixed an outlier Regular of 15.94 driving the home/national titles (median band lowered to 0.7x); home and national now say $18.39.

## QA round
- Titles: candidate lists in `copy_es.py` (e.g. "Gasolina barata en Zapopan, Jal. hoy: $23.29 | Gas o Menos"); the first that fits 60 chars wins (drop brand, then state, then shorten). Result: 0 of 1,578 over 60.
- Descriptions: candidate lists too, 155 max with a word-boundary cut as last resort: 0 over 155.
- Identical prices (min == max, n >= 2) use a dedicated sentence; `$0.00` appears on no page (checked all 1,578).
- `privacidad.html` and `soporte.html`: build adds description, canonical, theme-color and icon link to the head of the copies in `_site` (visible content unchanged) and both are in the sitemap.
- SEO pass: added twitter title/description/image, theme-color, robots max-image-preview; og:image (icon.png absolute), favicon, `lang="es-MX"` and canonical were already present; benefits headings changed from h3 to h2 so the heading order is h1 > h2 (same look); confirmed home links to all 32 states and each state page links to all its municipios (Jalisco: 114 of 114). No webfonts (system font stack); the only blocking resource is one small CSS file. Brand img alt is empty on purpose (decorative, next to the name text).
