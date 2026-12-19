"""Summarise the archived LESCO schedules. No public output."""
import csv
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).parent / "data"
BASE = "https://www.lesco.gov.pk/Notice_files/SDLS/"
with (DATA / "lesco-rows.csv").open() as source:
    rows = list(csv.DictReader(source))
kept = [r for r in rows if r["status"] == "listed"]
days = sorted({r["date"] for r in rows})
first, last = map(date.fromisoformat, (days[0], days[-1]))
span = [(first + timedelta(days=i)).isoformat() for i in range((last-first).days+1)]
windows = Counter(r["start"] + "-" + r["end"] for r in kept)


def division(name, sample):
    dates = defaultdict(set)
    for r in sample:
        if r["division"] == name:
            assert r["code"]
            dates[r["cir"], r["code"]].add(r["date"])
    repeated = sum(len(d) >= 2 for d in dates.values())
    return dict(listed=len(dates), repeated=repeated, pct=round(100*repeated/len(dates)),
                feeder_dates=sum(map(len, dates.values())))


def pdf_link(row):
    return BASE + quote(row["file"]) + "#page=" + row["page"]


names = ["GULBERG", "DEFENCE DIV", "DEFENCE EAST"]
feeders = [dict(r, source=pdf_link(r)) for r in kept
           if r["division"] == "GULBERG" and r["code"] in ("17513", "17522")]
sources = []
for line in (DATA / "lesco-files.sha256").read_text().splitlines():
    sha, name = line.split("  ")
    if "20-09-2026" not in name:
        sources.append(dict(url=BASE + quote(name), sha256=sha,
                            selected_dates=sorted({r["date"] for r in rows if r["file"] == name})))
fuel = {25: 18.3, 50: 29.1, 75: 40.3, 100: 52.4}
# In the fuel-input formula the two pound-to-kilogram conversions cancel.
factors = {"PM10": 0.31, "NOx": 4.41}
data = dict(
    scope="Planned entries across LESCO. No inference about actual interruption or generator use.",
    dates=days, missing_dates=sorted(set(span)-set(days)), total_rows=len(rows),
    status=Counter(r["status"] for r in rows), windows=windows,
    common_window_pct=round(100 * windows["0900-1400"] / len(kept), 1),
    divisions={name: division(name, kept) for name in names},
    definition="Circle plus feeder code within the printed division, counted once per distinct date. Only listed feeders enter the denominator.",
    named_feeders=feeders, source_files=sources,
    standby_litres_per_hour_by_load_pct=fuel, five_hours_at_75_pct_litres=5*fuel[75],
    fuel_source="https://emc.cat.com/n/api/pubdirect?media_string_id=LEHE1614-",
    generic_uncontrolled_diesel=dict(
        source="https://www.epa.gov/sites/default/files/2020-10/documents/c03s03.pdf#page=6",
        table="AP-42 Table 3.3-1, rating D, not model-specific or ambient concentrations",
        assumed_kg_per_litre=0.85, btu_per_lb=19300, lb_per_million_btu=factors,
        kg_per_100_litres={k: round(100*.85*19300*v/1e6, 6) for k,v in factors.items()}))
assert data["status"] == dict(listed=6989, cancelled=165, **{"not availed": 2, "group cancellation": 23})
assert len(days) == 40 and windows["0900-1400"] == 6517
assert [(d["repeated"],d["listed"]) for d in data["divisions"].values()] == [(62,90),(15,26),(26,123)]
assert [(r["date"][5:],r["sr"],r["page"]) for r in feeders] == [
    ("11-19","145","7"),("11-26","161","7"),("11-28","28","2"),("12-13","85","5"),("12-13","89","6")]
(DATA / "evidence.json").write_text(json.dumps(data, indent=2) + "\n")
