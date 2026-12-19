"""Build a claim-by-claim record for the draft from the schedule audit and archived observations."""
import csv
import json
import statistics
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
ROOT = DATA.parents[1]
REPORTS = ROOT.parents[2] / "site/public/report"
AIR = ROOT.parent / "lahore-still-air-nov-2026/analysis/data"
read = lambda path: json.loads(path.read_text())
meta = read(ROOT / "meta.json")
audit = read(DATA / "evidence.json")
evidence = []


def add(key, status, claim, value, source, method, **extra):
    evidence.append(dict(id=key, status=status, claim=claim, value=value, source=source,
                         method=method, **extra))


epa = audit["generic_uncontrolled_diesel"]
cat = audit["fuel_source"]
inventory = "https://urbanunit.gov.pk/Download/publications/Files/8/2023/Emission%20Inventory%20of%20Lahore%202023.pdf"
survey = "https://urbanunit.gov.pk/Download/publications/Files/8/2025/Environmental%20Industrial%20Mapping_21032025.pdf#page=39"
add("starts", "firsthand", "Starts heard in all seasons near one office between Guru Mangat Road and M.M. Alam Road",
    dict(starts_per_day=[4,6], average_duration_minutes=None, engines_running=None),
    "Author's account, 16 December 2026", "Recollection without a dated log. Starts need not be distinct grid failures.")
add("fuel", "specification", "Standby diesel litres per hour, Cat DE250E0, 250 kVA, 50 Hz",
    audit["standby_litres_per_hour_by_load_pct"], cat, "Standby column by percent load, LEHE1614-04 p.1. Used only to choose a round fuel rate.")
add("generator_rating", "scenario", "Assumed standby rating and power if all 50 sets run together",
    dict(sets=50, standby_kva_per_set=250, rated_power_factor=0.8, standby_kw_per_set=200,
         load_pct=75, assumed_kw_per_set=150, simultaneous_mw=7.5, rounded_litres_per_hour_per_set=40),
    [cat, survey.replace("#page=39", "#page=38")],
    "Cat DE250E0 standby example. 250 kVA × 0.8 × 75% = 150 kW per set. 50 × 150 kW = 7.5 MW. Round 40.3 L/h to 40. The Urban Unit industrial survey does not establish typical Gulberg commercial generator sizes.",
    measured=False)
add("factors", "reference", "Uncontrolled diesel engines up to 600 hp. Generic PM10 and NOx factors, rating D.",
    epa, epa["source"], "kg per litre = assumed density (kg/L) × 19,300 Btu/lb × factor (lb per million Btu) / 1e6. Pound conversions cancel. Footnote b assumes all PM is at most 1 micron. No local PM2.5 fraction measured.")
rates = {k: v/100 for k,v in epa["kg_per_100_litres"].items()}


price = 319
add("diesel_price","official_price","Pakistan high-speed diesel ex-depot price effective 16 December 2026",
    dict(pkr_per_litre=price,effective_date="2026-12-16"),
    ["https://ogra.org.pk/download/19260?lang=en","https://www.dawn.com/news/2051441/govt-cuts-diesel-rate-by-rs4-per-litre-petrol-price-unchanged"],
    "OGRA release of 15 Dec, p. 1, HSD row. Used as a benchmark only. Use one fixed price for all periods. Gross diesel expenditure excludes generator upkeep and replacement grid power. Actual purchases and customer charges are unknown.")


def scenario(sets=50, starts=5, minutes=12, days=90, lph=40):
    hours = starts * minutes * days / 60
    fuel = sets * hours * lph
    return dict(sets=sets, starts_per_set_per_day=starts, minutes_per_start=minutes,
                active_days=days, litres_per_hour_per_set=lph, hours_per_set=hours,
                diesel_litres=fuel, pkr_per_litre=price, diesel_cost_pkr=round(fuel*price,2),
                **{k+"_kg":round(v*fuel,6) for k,v in rates.items()})


def model(key, claim, values):
    add(key, "scenario", claim, values, ["starts","fuel","generator_rating","factors","diesel_price"],
        "L = engines × L/h × starts per day × minutes per run × active days / 60. Multiply by PKR/L for diesel spend and by kg/L for each pollutant. Constant fuel rate. No additional startup effect or atmospheric model.",
        place="Illustrative Gulberg II group, Lahore", measured=False)


model("one_hour", "One continuous hour for different group sizes", [scenario(n,1,60,1) for n in [1,10,25,50,100]])
model("accumulation", "Five 12-minute runs per active day, 50 sets", [scenario(days=d) for d in [1,7,30,60,90,365]])
model("fuel_precision","Using the original 75% standby fuel rate for all 90 days",[scenario(lph=40.3)])
model("one_business","One generator over a 30-day month. The fraction passed to customers is unknown.",[scenario(sets=1,days=30)])
assert scenario()["diesel_cost_pkr"] == 57420000
assert scenario(starts=1,minutes=15)["diesel_cost_pkr"] == 14355000
assert scenario(sets=1,days=30)["diesel_cost_pkr"] == 382800
model("duration", "Alternative start frequencies and durations across 90 active days",
      [scenario(starts=s,minutes=m) for m in (5,12,15,60) for s in (4,5,6)])
model("alternatives", "Shorter runtime, fewer sets, lighter load and a long scheduled window",
      [scenario(starts=1,minutes=30),scenario(sets=10),scenario(sets=25),scenario(lph=29.1),scenario(starts=1,minutes=300,days=1)])
add("inventory", "inventory", "Lahore emissions inventory, reported tons, treated as metric, based on 2021 inputs. Commercial covers several fuel uses.",
    {"PM2.5":{"commercial":1,"transport":397,"all":1120},"NOx":{"commercial":142,"all":6330}},
    inventory+"#page=41", "Table 3, printed totals. Gas oil discussion on following page. PDF p. 56 dates the inputs. The six PM2.5 figures sum to 1,119 versus a printed 1,120. Whole-ton figures limit precision.")
add("inventory_check", "scenario", "Runtime at which model PM would equal the printed commercial tonne if all model PM falls below 2.5 microns",
    {"hours_per_set":1000/scenario(50,1,60,1)["PM10_kg"],"sets":50}, ["one_hour","inventory"],
    "1000 kg divided by scenario kg/h. Scale check only. No estimate of missing mass or source share.")
add("industry", "survey", "Industrial mapping in Lahore Division",dict(sites=7475,districts=4,diesel_pct_of_generators=99),
    survey,"Urban Unit, industrial mapping summary and figure 25. Industrial sites only.")
OSM = read(DATA / "osm-gulberg2-box.json")
def kind(t):
    a, b, sh, o, to = t.get("amenity"), t.get("building"), t.get("shop"), t.get("office"), t.get("tourism")
    if a in ("hospital", "clinic") or t.get("healthcare") in ("hospital", "clinic"): return "hospitals and clinics"
    if sh == "mall" or (b == "retail" and not sh): return "malls and plazas"
    if to in ("hotel", "guest_house") or b == "hotel": return "hotels and guest houses"
    if a == "bank": return "banks"
    if o or b in ("office", "commercial"): return "offices and commercial buildings"
    if a in ("restaurant", "cafe", "fast_food", "ice_cream"): return "restaurants and cafes"
    if a in ("school", "college", "university"): return "schools and colleges"
    if sh: return "shops"
    if b and t.get("name"): return "other named buildings"
seen, osm_n = set(), Counter()
for e in OSM["elements"]:
    k = kind(e["tags"])
    if not k: continue
    ident = (e["tags"].get("name", "").lower().strip() or (e["type"], e["id"]), round(e["lat"], 3), round(e["lon"], 3))
    if ident in seen: continue
    seen.add(ident); osm_n[k] += 1
add("map", "map", "Selected map features inside the author's Gulberg II rectangle",
    dict(box=OSM["box"],as_of=OSM["osm_base"],features=sum(osm_n.values()),by_kind=osm_n),
    "OpenStreetMap contributors, ODbL, via Overpass, 16 Dec 2026. https://www.openstreetmap.org/",
    "Selected tags in osm-gulberg2-box.json. Match lower-case name and coordinates rounded to 3 decimals, using feature ID if unnamed. Occupants and buildings can overlap. No generator count.")
for key in ("dates","missing_dates","status","windows","divisions","named_feeders","source_files"):
    add("lesco_"+key, "schedule", "LESCO approved lists, "+key.replace("_"," "), audit[key],
        ["lesco-rows.csv","lesco-files.sha256"],audit["definition"] if key=="divisions" else
        "26 Oct to 16 Dec 2026. One version per date. Exclude cancelled, not availed and Model Town group cancellation on Nov 28 from retained entries. All service areas unless filtered. Source URLs and SHA-256 in lesco_source_files.")
rows = list(csv.DictReader((DATA/"lesco-rows.csv").open()))
gul = [r for r in rows if r["status"]=="listed" and r["division"]=="GULBERG"]
scheduled = {d:len({(r["cir"],r["code"]) for r in gul if r["date"]==d}) for d in audit["dates"]}
add("lesco_summary","schedule","All service areas, scheduled entries only",
    dict(numbered=len(rows), calendar_days=52, days_found=len(scheduled), common_window_percent=audit["common_window_pct"],
         gulberg_distinct_feeders_by_day=scheduled, nov28_gulberg=[r for r in gul if r["date"]=="2026-11-28"]),
    "lesco-rows.csv","Count entries and, separately, unique listed circle/code pairs within Gulberg per day.")
still = "lahore-still-air-nov-2026"
smog = "lahore-smog-sources"
url = lambda slug: "https://hamarihawa.org/report/"+slug+"/data.json"
def prior(slug, key):
    return next(e for e in read(REPORTS/slug/"data.json")["evidence"] if e["id"]==key)


heights = prior(smog, "mixing_height")
add("season", "reanalysis", heights["claim"], heights["blh_m"],url(smog),heights["source"]+". Mean boundary-layer height in metres by calendar month, all hours.")
city = prior(still, "lahore_days")["value"]["days"]
paired = [dict(date=d,listed=n,pm25_ug_m3=city[d]) for d,n in scheduled.items() if d in city]
r = statistics.correlation([v["listed"] for v in paired],[v["pm25_ug_m3"] for v in paired])
add("paired_days","association","Gulberg daily planned feeder counts against Lahore daily PM2.5",
    dict(n=len(paired),pearson_r=r,points=paired),["lesco_summary",url(still)],
    "Same date, intersection only. Pearson correlation. Zero only when a list exists but Gulberg has no retained entry. IQAir day appears to run 05:00–05:00 PKT on the date checked. No weather adjustment or inference of causation.")
cap = read(AIR/"iqair-2026-11-29T1837PKT.json")["capture"]
lid = prior(still,"lid")["value"]["hours"]
hourly = prior(still,"lahore_hours")["value"]["hours"]
stations = ["kickstart-mm-alam","gurumangat-rd-b-lhe","gulberg-iii-lahore"]
obs = []
for day in (28,29):
    for h in range(7,15):
        stamp = f"2026-11-{day} {h:02d}:00"
        index = (day-27)*24+h-5
        obs.append(dict(time_pkt=stamp,lahore=hourly[stamp],mixing_height_m=lid[stamp],
                        **{s:dict(cap["stations"][s]["h"]).get(index) for s in stations}))
add("hourly","observation_and_model","Hourly PM2.5 (µg/m³) alongside GFS mixing height (m)",
    dict(operators={s:cap["stations"][s]["f"] for s in stations},hours=obs),
    [url(still),"scripts/reports/"+still+"/analysis/data/iqair-2026-11-29T1837PKT.json"],
    "Hours by start in Pakistan time, index 0 = 27 Nov 05:00 PKT. Null means missing. No verification that a monitor uses a named feeder. GFS is modelled. IQAir readings as displayed.")
assert len(paired)==23 and round(r,2)==-.04 and obs[2]["kickstart-mm-alam"]==300
assert scenario()["PM10_kg"]==915.399 and sum(osm_n.values())==229
model("restored", "Fuel and direct generator exhaust avoided when 15, 30 or 60 minutes are restored daily over 90 days",
      [scenario(starts=1,minutes=m) for m in (15,30,60)])
add("drums","scenario","200-litre drums of diesel used at one hour per day",
    {str(d):scenario(days=d)["diesel_litres"]/200 for d in (1,7,30,60,90,365)},
    "accumulation","Divide fuel litres by an assumed 200 litres per drum. Illustration only.")
add("feeder_hours","schedule","Total scheduled hours per named line",
    {code:sum((int(r["end"][:2])-int(r["start"][:2])) for r in audit["named_feeders"] if r["code"]==code) for code in ("17513","17522")},
    "lesco_named_feeders","All five windows start and end on the hour. Not measured downtime.")
add("shimla","reporting","Restriction on commercial generator use around Shimla Hill",{"year":2024},"https://www.dawn.com/news/1868819","Historical news context only.")
add("complaints","reporting","Consumer complaints about supply in January 2026 despite LESCO statements on load-shedding",
    {"date":"2026-01-16"},"https://www.dawn.com/news/1967161","Dawn reporting, independent of this schedule sample.")
# One-zone ventilation model. The source monitor may already include engine emissions.
import math
reading = read(DATA/"gulberg-iii-20261216.json")
gfs = read(DATA/"gfs-20261216.json")
weather = gfs["hourly"]
hour = weather["time"].index("2026-12-16T20:00")
u = weather["wind_speed_10m"][hour]
depth = weather["boundary_layer_height"][hour]
reference = reading["pm25_ug_m3"]
add("gulberg_iii","observation","One PM2.5 sensor display at 20:43 PKT, 16 December 2026",
    reading,reading["source"],"Small sensor operated by The Urban Unit via AirGradient. Display timestamp converted from UTC to PKT. Averaging interval unknown. Not a neighbourhood average or a clean-air baseline.")
add("evening_weather","forecast","NOAA GFS via Open-Meteo, hourly model values for Lahore",
    dict(time_pkt=weather["time"][hour],wind_10m_m_s=u,boundary_layer_height_m=depth,
         grid_point=[gfs["latitude"],gfs["longitude"]],retrieved=gfs["retrieved_pkt"]),
    gfs["url"],"20:00 local model hour, held constant. Grid-cell values used as proxies, not street measurements.")


def increment(engines=50,minutes=60,side=1500,height=depth,wind=u):
    q = scenario(engines,1,60,1)["PM10_kg"] * 1e9 / 3600
    delta = q/(wind*side*height)*(-math.expm1(-wind*minutes*60/side))
    return dict(engines=engines,minutes=minutes,side_m=side,height_m=height,wind_m_s=wind,
                emissions_ug_s=q,added_ug_m3=delta,illustrative_total_ug_m3=reference+delta,
                percent_increase=100*delta/reference)


cases = [increment(),increment(minutes=12),increment(minutes=30),increment(10),increment(100),
         increment(height=100),increment(height=200),increment(side=3000),increment(wind=1)]
assert round(cases[0]["added_ug_m3"],1)==18.8 and round(cases[0]["illustrative_total_ug_m3"],1)==167.7
add("circle","scenario","End-of-run mean extra primary particles in a hypothetical ventilated square",
    dict(reference_ug_m3=reference,litres_per_hour_per_set=40,pm25_assumed_fraction_of_pm10=1,cases=cases),
    ["gulberg_iii","evening_weather","factors","one_hour"],
    "Uniform mixing. Extra concentration starts at zero. dC/dt=Q/(L²H)−uC/L. Therefore ΔC=Q(1−exp(−ut/L))/(uLH). Q in µg/s, L and H in m, t in seconds. EPA footnote b size assumption. Fixed reference plus an additional source, not source attribution or a prediction. No deposition, secondary chemistry, vertical loss or plume detail. Circle areas proportional to concentration.",
    measured=False)

latest = read(DATA/"gulberg-iii-2047.json")
add("gulberg_iii_2047","observation","Gulberg III small sensor display at 20:47 PKT",latest,
    latest["source"],"Separate AirGradient snapshot. Its averaging period is unknown. We did not observe generator activity or a corresponding IQAir AQI.")
bp = [[0,9,0,50],[9.1,35.4,51,100],[35.5,55.4,101,150],[55.5,125.4,151,200],
      [125.5,225.4,201,300],[225.5,325.4,301,500]]


def aqi(c):
    c = math.floor(10*c)/10
    for lo,hi,a,b in bp:
        if lo <= c <= hi:
            return math.floor(a+(b-a)*(c-lo)/(hi-lo)+.5)
    raise ValueError(c)


def hourly_delta(case):
    # Integral of on-period buildup plus off-period exponential washout through minute 60.
    k = case["wind_m_s"]/case["side_m"]
    t = 60*case["minutes"]
    eq = case["emissions_ug_s"]/(case["wind_m_s"]*case["side_m"]*case["height_m"])
    end = case["added_ug_m3"]*math.exp(-k*(3600-t))
    return (eq*t-end/k)/3600


avg = hourly_delta(cases[0])
end = cases[0]["added_ug_m3"]
rows_aqi = []
for source,pm in [("gulberg_iii",reference),("gulberg_iii_2047",latest["pm25_ug_m3"]),("hypothetical",225.4)]:
    rows_aqi.append(dict(reference=source,assumed_constant_ug_m3=pm,start_index=aqi(pm),
                         first_hour_mean_ug_m3=pm+avg,first_hour_index=aqi(pm+avg),
                         end_ug_m3=pm+end,end_index=aqi(pm+end)))
assert [(x["start_index"],x["first_hour_index"],x["end_index"]) for x in rows_aqi]==[(224,239,243),(226,241,244),(300,331,338)]
add("aqi_model","scenario","Calculated US PM2.5 index equivalents. Neither observed AQI changes nor IQAir station or city readings.",
    dict(breakpoints_pm_low_high_index_low_high=bp,first_hour_extra_ug_m3=avg,end_extra_ug_m3=end,rows=rows_aqi,
         hours=1,additional_engines=50,measured_engine_count=None,verified_outage=None),
    ["circle","gulberg_iii","gulberg_iii_2047","https://aqs.epa.gov/aqsweb/documents/codetables/aqi_breakpoints.html",
     "https://www.iqair.com/support/knowledge-base/iqair-implements-2024-update-to-u-s-epa-air-quality-index-aqi"],
    "Hold each reference fixed for one hour. One continuous run from minute zero. Integrate the modelled increment, including ventilation after stopping. With k=u/L and Ceq=Q/(uLH), hour mean increment = (Ceq × runtime_seconds − increment_at_3600s/k)/3600. Add to PM2.5 before converting. Truncate concentration to tenths, interpolate EPA breakpoints, round to nearest index. Assumes PM2.5 drives the index. 225.4 is the upper concentration breakpoint for AQI 300. End values are instantaneous scale comparisons only.",
    measured=False)

doc = dict(report=meta["title"],status="unpublished English draft",version="2026-12-16f",
           note="All scenarios are hypothetical. IQAir data remain subject to original terms. No measured generator count, runtime or source contribution.",
           inputs=["Gulberg-sources.pdf","lesco-rows.csv","lesco-files.sha256",url(still),url(smog)],evidence=evidence)
(DATA/"report.json").write_text(json.dumps(doc,indent=1,ensure_ascii=False)+"\n")
