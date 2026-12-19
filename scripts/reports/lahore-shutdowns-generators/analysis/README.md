# Evidence for "When Lahore loses power, what do generators emit?"

Published on 19 December 2026 at https://hamarihawa.org/report/lahore-shutdowns-generators/ in English, Urdu and Hindi. The evidence was prepared on 16 December and sent privately to Dawn with a two-page briefing, which Dawn reported on 19 December (https://www.dawn.com/news/2052327/). The published page uses the same evidence file; only its status line changed.

## Reproduce the report

Use Python 3.12. From this directory run `python parse_lesco.py` with pdfplumber 0.11.11 if regenerating from the original PDFs. Otherwise start with the included CSV. Run `python build_evidence.py` and then `python model.py`. The latter joins the earlier HamariHawa archives and emits data/report.json for the full report. The five 12-minute runs are illustrative. They do not convert a reported frequency into measured duration.

From the parent folder run `python3.12 -I build_public.py`. It fills `article.<lang>.tmpl.html` with the charts, icon rows and tables drawn from data/report.json and the words in `strings.<lang>.json`, writes `article.<lang>.html` and `meta.json`, and puts data.json, the CSV tables, `report.js` and `report.css` into `site/public/report/lahore-shutdowns-generators/`. Then, from the repository root, `python3.12 -I scripts/build-reports.py` and `python3.12 -I scripts/build-pages.py` build the page and the reports list. `share.html` is the page from which `share.jpg` was made (a 1200 by 630 screenshot).

The scripts that made the private briefing, its PDFs and the offline source pack are not part of the repository, and neither are the copies of third-party documents under sources/. data/report.json links every original document.

The source manifest in data/lesco-files.sha256 includes a September file outside the sample. The remaining 31 public PDFs matched the live LESCO files on 16 December. The PDF directory is local and ignored. data/evidence.json includes each original URL, checksum and dates selected. To restore PDFs use the named files from the manifest. The older fetch_lesco.py was for discovery only.

## Audit notes

- Read the actual PDF table cells. Wrapped codes and time windows were missed by the earlier line parser. Use dates from headings, through 16 December inclusive. Exclude 17 December even where it shares a file. On 1, 8, 9 and 15 December more than one file lists the same date. Compare key fields and use the lexicographically first file per date. Thirty files supply rows.
- Count displayed rows. On 5 November there are 125 rows numbered to 177. On 13 December there are 173 rows, with numbers 2 and 3 repeated and one missing code (Shahpur). The uncoded entry contributes to the row and time totals only. Never extrapolate skipped numbers or missing dates.
- Remove explicit cancellations, “not availed” notes and all Model Town rows 4–27 on 28 November per the page 3 abstract. One of those 24 already has a row cancellation. Keep the five separate Rehman Park rows that day. Counts are scheduled entries across the entire utility. They are neither unique events nor confirmed interruptions.
- Only the division comparison collapses same-date appearances of a feeder. Use the printed division, circle and code. Defence East on 19 November lists 98732 at rows 67 and 68. It counts for one date. The denominator excludes never-listed feeders.
- Caterpillar LEHE1614-04 p. 1 supplies standby rates only. The AP-42 example is independent and uses fuel input for uncontrolled diesel engines up to 600 hp. Do not extrapolate it to a neighbourhood or infer PM2.5 concentration from mass.
- The previous draft and retired charts are retained locally in previous/. The import extract remains unused. The map extract gives neighbourhood context only.

## Gulberg III circle

The AirGradient value in data/gulberg-iii-20261216.json was captured from the public monitor page at 20:44 PKT. The page changes over time. The saved timestamp is the sensor display time. AirGradient credits The Urban Unit and lists CC BY-SA 4.0. The weather input is the 20:00 local GFS grid value in data/gfs-20261216.json from Open-Meteo. The scenario centres a hypothetical square on the Gulberg III observation, independently of the map count in Gulberg II. It treats the observation as a fixed reference and adds a hypothetical source. It never infers the measured generator share.

The analytical solution and cases live in model.py. The area of the orange annulus relative to the centre equals the modelled increment divided by the observation. report.js varies the inputs. print_report.py runs control checks and exports the default graphic.

## US PM2.5 index scenarios

data/gulberg-iii-2047.json records a second sensor snapshot. It is an independent starting point. No change between snapshots is attributed to an engine. The model holds each reference fixed for an hour. The 300 example uses the upper breakpoint of 225.4 µg/m³. The end of a one-hour run and the mean over the hour are different. model.py integrates the added concentration before conversion. report.js includes the decay after a shorter run. The resulting index equivalents are hypothetical and do not reproduce a live IQAir display or a city AQI. The evidence file contains inputs and both columns in aqi_model.

## Private source pack (not in the repository)

sourcebook.py uses pypdfium2, Chromium, Playwright and pdftotext. Its inputs are archived locally under sources/. The source guide maps the original pages to the positions in the assembled PDF. package_report.py checks November hourly rows against the station archive, issues a SHA-256 manifest, re-opens the ZIP and runs verify.py on the extracted files. The September hash is filtered from the outgoing manifest. The ZIP omits personal correspondence, unused map tags and unrelated IQAir stations. OGRA's ex-depot price on the release dated 15 December is used at a fixed rate from 16 December. The original 40.3 L/h case is retained beside the rounded default.
