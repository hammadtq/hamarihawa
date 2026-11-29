# Evidence for "A winter night in Lahore, hour by hour"

Inputs and scripts behind the HamariHawa explainer and report published on 30 November 2026. Paths are relative to this folder.

## Inputs (`data/`)

- `iqair-2026-11-29T1837PKT.json`: IQAir hourly and daily history for Lahore, its 57 linked stations (PM2.5 only) and 8 other cities, read at 18:37 PKT on 29 November. Its `note` and `method` fields say how it was read.
- `iqair-first-read-2026-11-29T1655PKT.json`: an earlier read of the Lahore city page, used for the hours from 5 pm and 6 pm on 27 November.
- `metar/`: airport weather reports (METAR) for Lahore, Faisalabad, Multan, Sialkot and Amritsar from the Iowa Environmental Mesonet archive, 15 to 29 November (times in UTC).
- `day-summaries/`: HamariHawa's daily fire archive for 1 to 29 November, keeping the spots within 250 km of Lahore (`fetch_days.py`).
- `forecast/`: Open-Meteo responses fetched at 16:51 PKT on 29 November (CAMS PM2.5; ECMWF, GFS and ICON weather).
- `series.json`: the series the charts draw, written by `build_evidence.py`.

## Scripts

1. `python3 build_evidence.py` writes `site/public/report/lahore-still-air-nov-2026/data.json`, one entry per claim, and stops if one of its own checks fails.
2. `python3 render_article.py` fills `article.<lang>.tmpl.html` with those values. It stops if the three languages do not use the same values.
3. `python3.12 charts.py en` (and `ur`, `hi` once `strings.<lang>.json` exist) draws the charts.
4. `python3.12 -I scripts/build-reports.py` (from the repository root) builds the page.

## Limits

- IQAir readings are as displayed, from many operators, and are revised after first display.
- Fire counts are near-real-time detections; fog and cloud hide fires; 29 November was incomplete at retrieval.
- Wind, fog and visibility come from one airport per city.
- The draft was checked once by an independent recomputation from the raw files, and corrected.

## The animation and the share image

- `site/public/report/lahore-still-air-nov-2026/night.js` draws the hour-by-hour animation at the top of the page. It reads `data.json` (entries `lahore_hours` and `lid`); the words come from the `data-` attributes of the `.nightanim` element in each language's template. `meta.json` lists it under `scripts`, and `build-reports.py` adds the script tag.
- `share.html` is the page from which `share.jpg` was made: copy it next to `night.js`, serve the site locally and take a 1200 by 630 screenshot. It shows the frame for 2 am on 29 November.
