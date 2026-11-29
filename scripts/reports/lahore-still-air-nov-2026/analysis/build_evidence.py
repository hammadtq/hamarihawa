# Every number in the still-air report, computed from the files in data/. python3 build_evidence.py
# Writes site/public/report/lahore-still-air-nov-2026/data.json (the evidence list) and data/series.json (the
# series the charts draw). Parses on Python 3.9.
import csv, glob, json, math, os, re, statistics, datetime as D

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "..", "..", "..", "..", "site", "public", "report", "lahore-still-air-nov-2026")
os.makedirs(OUT, exist_ok=True)
PKT = D.timedelta(hours=5)
E = []
def rnd(x): return int(math.floor(x + 0.5))  # halves round up
def r1(x): return math.floor(x * 10 + 0.5) / 10
def add(id, claim, value, source, method): E.append({"id": id, "claim": claim, "value": value, "source": source, "method": method})
def mean(v): return sum(v) / len(v)

# ---------------------------------------------------------------- 1. IQAir, Lahore city figure, hour by hour
CAP = json.load(open(os.path.join(DATA, "iqair-2026-11-29T1837PKT.json"), encoding="utf-8"))["capture"]
FIRST = json.load(open(os.path.join(DATA, "iqair-first-read-2026-11-29T1655PKT.json"), encoding="utf-8"))
BASE = D.datetime(2026, 11, 27, 0) + PKT          # hour 0 of the capture, in Pakistan time
def pk(h): return BASE + D.timedelta(hours=h)
def hr(mo, d, hh): return int((D.datetime(2026, mo, d, hh) - BASE).total_seconds() // 3600)
cols = CAP["lahore"]["hourly_cols"]
CITY = {r[0]: dict(zip(cols[1:], r[1:])) for r in CAP["lahore"]["hourly"]}
LAST = hr(11, 29, 17)   # the hour from 5 pm on 29 Nov; the hour from 6 pm was still running at the capture and is left out
assert max(CITY) == LAST + 1
del CITY[LAST + 1]
for r in FIRST["rows"]:  # the two hours that had left IQAir's window by the second capture
    t = D.datetime.strptime(r[0], "%Y-%m-%d %H:%M"); h = int((t - BASE).total_seconds() // 3600)
    if h not in CITY and h >= hr(11, 27, 17): CITY[h] = dict(zip(cols[1:], r[1:]))
# where the two reads overlap, how far apart are they?
ov = [abs(dict(zip(cols[1:], r[1:]))["pm25"] - CITY[int((D.datetime.strptime(r[0], "%Y-%m-%d %H:%M") - BASE).total_seconds() // 3600)]["pm25"]) for r in FIRST["rows"][2:]]
assert sorted(CITY) == list(range(hr(11, 27, 17), LAST + 1))
PM = {h: v["pm25"] for h, v in CITY.items()}
N1 = list(range(hr(11, 27, 19), hr(11, 28, 8) + 1)); N2 = list(range(hr(11, 28, 19), hr(11, 29, 8) + 1))  # hours from 7 pm to 8 am
assert len(N1) == len(N2) == 14
def peak(hs, s=PM):
    h = max(hs, key=lambda x: s[x]); return h, s[h]
def low(hs, s=PM):
    h = min(hs, key=lambda x: s[x]); return h, s[h]
A28 = list(range(hr(11, 28, 10), hr(11, 28, 17) + 1)); A29 = list(range(hr(11, 29, 10), hr(11, 29, 17) + 1))
p1, p2 = peak(N1), peak(N2); l28, l29 = low(A28), low(A29)
m1, m2 = mean([PM[h] for h in N1]), mean([PM[h] for h in N2])
over300 = [h for h in N2 if PM[h] >= 300]; over300_1 = [h for h in N1 if PM[h] >= 300]
above = [h for h in range(hr(11, 28, 12), LAST + 1) if PM[h] > p1[1]]  # hours of the second night above the first night's highest hour
def clock(h): return pk(h).strftime("%Y-%m-%d %H:%M")
assert pk(p1[0]) == D.datetime(2026, 11, 28, 7) and pk(p2[0]) == D.datetime(2026, 11, 29, 2)          # "7 am", "2 am"
assert pk(l28[0]) == D.datetime(2026, 11, 28, 14) and pk(l29[0]) == D.datetime(2026, 11, 29, 15)      # "2 pm", "3 pm"
assert above == list(range(hr(11, 28, 21), hr(11, 29, 8) + 1)) and not over300_1   # "from 9 pm to 8 am, 12 hours in a row"
day28 = [PM[h] for h in range(hr(11, 28, 0), hr(11, 28, 23) + 1)]
add("lahore_hours", "IQAir's hourly city figure for Lahore, PM2.5 in micrograms per cubic metre, from the hour starting 5 pm on 27 Nov to the hour starting 5 pm on 29 Nov 2026 (Pakistan time), and what it did on the two nights",
    {"at_1700_27": PM[hr(11, 27, 17)], "at_1700_28": PM[hr(11, 28, 17)], "at_1700_29": PM[hr(11, 29, 17)],
     "at_1700_27_r": rnd(PM[hr(11, 27, 17)]), "at_1700_28_r": rnd(PM[hr(11, 28, 17)]), "at_1700_29_r": rnd(PM[hr(11, 29, 17)]),
     "night_hours": 14, "night1_mean": rnd(m1), "night2_mean": rnd(m2), "night2_over_night1_pct": rnd((m2 / m1 - 1) * 100),
     "night1_peak": rnd(p1[1]), "night1_peak_time": clock(p1[0]), "night2_peak": rnd(p2[1]), "night2_peak_time": clock(p2[0]),
     "night1_hours_300_plus": len(over300_1), "night2_hours_300_plus": len(over300), "night2_hours_above_night1_peak": len(above), "night2_above_from": clock(min(above)), "night2_above_to": clock(max(above)),
     "afternoon_low_28": rnd(l28[1]), "afternoon_low_28_time": clock(l28[0]), "afternoon_low_29": rnd(l29[1]), "afternoon_low_29_time": clock(l29[0]),
     "rise_27_1700_to_peak": rnd(p1[1] - PM[hr(11, 27, 17)]), "rise_27_hours": p1[0] - hr(11, 27, 17),
     "rise_28_low_to_peak": rnd(p2[1] - l28[1]), "rise_28_hours": p2[0] - l28[0],
     "rise_1700_27_to_peak_29": rnd(p2[1] - PM[hr(11, 27, 17)]), "rise_1700_27_to_peak_29_hours": p2[0] - hr(11, 27, 17),
     "peak_29_times_1700_27": r1(p2[1] / PM[hr(11, 27, 17)]),
     "mean_28_from_hours": rnd(mean(day28)), "who_24h_guideline": 15, "night2_peak_times_who": rnd(p2[1] / 15),
     "overlap_hours_between_reads": len(ov), "overlap_max_difference": max(ov),
     "hours": {clock(h): PM[h] for h in sorted(PM)}},
    "IQAir Lahore city page, History, hourly, read 29 Nov 2026 at 18:37 PKT (data/iqair-2026-11-29T1837PKT.json); the hours from 5 pm and 6 pm on 27 Nov from an earlier read at about 16:55 PKT (data/iqair-first-read-2026-11-29T1655PKT.json)",
    "Hours are named by their start. A night is the 14 hours from 7 pm to 8 am inclusive. Afternoon low = lowest hour from 10 am to 5 pm. The hour from 6 pm on 29 Nov was still running at the capture and is left out. IQAir's city figure is the median of the stations reporting in the hour and is revised after first display. WHO 24-hour guideline for PM2.5 (2021): 15 micrograms per cubic metre.")

# ---------------------------------------------------------------- 2. IQAir daily figures for the month
dcols = CAP["lahore"]["daily_cols"]
DAILY = {r[0]: r[2] for r in CAP["lahore"]["daily"] if r[2] is not None and r[0] <= "2026-11-28"}
assert len(DAILY) == 29 and min(DAILY) == "2026-10-31"
rank = sorted(DAILY, key=lambda k: -DAILY[k])
assert rank[:2] == ["2026-11-02", "2026-11-28"]
_dk = sorted(DAILY); _runs = []; _cur = []
for a, b in zip(_dk, _dk[1:]):
    if DAILY[b] > DAILY[a]: _cur.append(b)
    else:
        if _cur: _runs.append(_cur)
        _cur = []
if _cur: _runs.append(_cur)
LONGEST = max(_runs, key=len)
assert LONGEST == ["2026-11-18", "2026-11-19", "2026-11-20", "2026-11-21"] and sorted(len(r) for r in _runs)[-2] == 2 and DAILY["2026-11-22"] < DAILY["2026-11-21"]
since = [k for k in sorted(DAILY) if "2026-11-02" < k < "2026-11-28"]
assert all(DAILY[k] < DAILY["2026-11-28"] for k in since)
# does IQAir's daily figure follow the Pakistan-time day? compare with the mean of the 24 hourly figures
utc28 = [PM[h] for h in range(hr(11, 28, 5), hr(11, 29, 4) + 1)]   # 28 Nov by UTC = 5 am on 28 Nov to 5 am on 29 Nov in Pakistan
assert len(utc28) == 24 and abs(mean(utc28) - DAILY["2026-11-28"]) < 0.05, mean(utc28)
add("lahore_days", "IQAir's daily PM2.5 figure for Lahore, 31 Oct to 28 Nov 2026, micrograms per cubic metre",
    {"days": DAILY, "n_days": len(DAILY), "longest_run_of_rises_days": len(LONGEST), "longest_run_of_rises": LONGEST, "runs_of_rises": [len(r) for r in _runs], "d27": rnd(DAILY["2026-11-27"]), "d28": rnd(DAILY["2026-11-28"]), "d02": rnd(DAILY["2026-11-02"]),
     "d26": rnd(DAILY["2026-11-26"]), "d25": rnd(DAILY["2026-11-25"]), "d24": rnd(DAILY["2026-11-24"]), "d13": rnd(DAILY["2026-11-13"]),
     "rank_28": rank.index("2026-11-28") + 1, "days_between_02_and_28_all_lower": len(since),
     "d28_times_who_24h": rnd(DAILY["2026-11-28"] / 15), "lowest_day": min(DAILY, key=DAILY.get), "lowest": rnd(min(DAILY.values())),
     "mean_of_24_hours_from_midnight_28": rnd(mean(day28)), "mean_of_24_hours_from_5am_28": r1(mean(utc28)), "iqair_28": DAILY["2026-11-28"]},
    "IQAir Lahore city page, History, daily, read 29 Nov 2026 at 18:37 PKT; data/iqair-2026-11-29T1837PKT.json",
    "As displayed by IQAir. 29 Nov is left out because the day was not over. IQAir's figure for 28 Nov equals the mean of our 24 hourly city figures from 5 am on 28 Nov to 4 am on 29 Nov, Pakistan time (the day by UTC), not the mean from midnight to midnight, so each IQAir day here runs from 5 am to 5 am in Pakistan. Checked on that one day only, the only full day in our hourly capture.")

# ---------------------------------------------------------------- 3. The stations
ST = {k: {"from": v["f"], "h": {a: b for a, b in v["h"] if b is not None}} for k, v in CAP["stations"].items()}
NEED = 11
both, rows = [], []
for k, s in ST.items():
    a = [s["h"][h] for h in N1 if h in s["h"]]; b = [s["h"][h] for h in N2 if h in s["h"]]
    if len(a) >= NEED and len(b) >= NEED:
        rows.append({"station": k, "from": s["from"], "night1": rnd(mean(a)), "night2": rnd(mean(b)), "change_pct": rnd((mean(b) / mean(a) - 1) * 100), "_d": mean(b) - mean(a)})
rows.sort(key=lambda r: -r["_d"])
up = [r for r in rows if r["_d"] > 0]; down = [r for r in rows if r["_d"] <= 0]
epa = [r for r in rows if r["from"] == "Punjab Environmental Protection Agency"]
peaks = sorted(((max(s["h"][h] for h in N2 if h in s["h"]), k) for k, s in ST.items() if any(h in s["h"] for h in N2)), reverse=True)
over300st = sum(1 for k, s in ST.items() if any(s["h"].get(h, 0) >= 300 for h in N2))
over300st1 = sum(1 for k, s in ST.items() if any(s["h"].get(h, 0) >= 300 for h in N1))
for r in rows: del r["_d"]
assert sorted(r["station"] for r in down) == ["askari-10", "wagha-border"]
add("stations", "Lahore's IQAir stations on the two nights: mean PM2.5 over the hours from 7 pm to 8 am, micrograms per cubic metre",
    {"stations_in_capture": len(ST), "stations_with_both_nights": len(rows), "higher_on_second_night": len(up), "lower_on_second_night": len(down),
     "lower_names": [r["station"] for r in down], "median_change_pct": rnd(statistics.median([r["change_pct"] for r in rows])),
     "operators": len(set(s["from"] for s in ST.values())),
     "epa_stations_with_both_nights": len(epa), "epa_higher": sum(1 for r in epa if r["change_pct"] > 0),
     "stations_reaching_300_night1": over300st1, "stations_reaching_300_night2": over300st, "reaching_300_counted_over": len(ST),
     "highest_hour_night2": rnd(peaks[0][0]), "highest_hour_night2_station": peaks[0][1],
     "lowest_station_night2": min(rows, key=lambda r: r["night2"])["station"], "lowest_station_night2_mean": min(r["night2"] for r in rows),
     "highest_station_night2": max(rows, key=lambda r: r["night2"])["station"], "highest_station_night2_mean": max(r["night2"] for r in rows),
     "rows": rows},
    "IQAir station pages linked from the Lahore city page, read 29 Nov 2026, 18:37 to 18:39 PKT; data/iqair-2026-11-29T1837PKT.json",
    "A station counts if it has at least %d of the 14 hourly readings on each night. Readings are as displayed; the stations belong to many operators and are not independently quality-checked. Some government stations repeat the same value in separate hours." % NEED)

# ---------------------------------------------------------------- 4. Gases in the city figure
def gas(k, hs): return [CITY[h][k] for h in hs if CITY[h].get(k) is not None]
EV1 = list(range(hr(11, 27, 19), hr(11, 27, 23) + 1)); EV2 = list(range(hr(11, 28, 19), hr(11, 28, 23) + 1))
AF28 = list(range(hr(11, 28, 12), hr(11, 28, 16) + 1)); AF29 = list(range(hr(11, 29, 12), hr(11, 29, 16) + 1))
co2p = peak(EV2, {h: CITY[h]["co"] for h in EV2}); co1p = peak(EV1, {h: CITY[h]["co"] for h in EV1})
assert pk(co2p[0]) == D.datetime(2026, 11, 28, 23)  # "11 pm"
pm10p = peak(N2, {h: CITY[h]["pm10"] for h in N2})
add("gases", "IQAir's Lahore city figures for nitrogen dioxide, carbon monoxide and PM10 on the two evenings (7 pm to 11 pm) and the afternoons (noon to 4 pm), micrograms per cubic metre as displayed",
    {"no2_evening1_mean": rnd(mean(gas("no2", EV1))), "no2_evening2_mean": rnd(mean(gas("no2", EV2))),
     "no2_afternoon28_mean": rnd(mean(gas("no2", AF28))), "no2_afternoon29_mean": rnd(mean(gas("no2", AF29))),
     "co_evening1_mean": rnd(mean(gas("co", EV1))), "co_evening2_mean": rnd(mean(gas("co", EV2))),
     "co_evening1_peak": rnd(co1p[1]), "co_evening2_peak": rnd(co2p[1]), "co_evening2_peak_time": clock(co2p[0]),
     "co_afternoon28_mean": rnd(mean(gas("co", AF28))), "co_evening2_over_evening1": r1(mean(gas("co", EV2)) / mean(gas("co", EV1))),
     "pm25_evening1_mean": rnd(mean([PM[h] for h in EV1])), "pm25_evening2_mean": rnd(mean([PM[h] for h in EV2])),
     "pm10_night2_peak": rnd(pm10p[1]), "pm10_night2_peak_time": clock(pm10p[0]),
     "hours": {clock(h): {k: CITY[h].get(k) for k in ("no2", "co", "pm10", "so2", "o3")} for h in sorted(CITY)}},
    "IQAir Lahore city page, History, hourly, read 29 Nov 2026 at 18:37 PKT; data/iqair-2026-11-29T1837PKT.json",
    "As displayed. IQAir does not say on the page how many stations report each gas, so these city figures may rest on few instruments; the carbon monoxide figure jumps from hour to hour. Used only to compare one evening with the next.")

# ---------------------------------------------------------------- 5. Other cities
CN = {"pakistan/punjab/faisalabad": "Faisalabad", "pakistan/punjab/gujranwala": "Gujranwala", "pakistan/punjab/multan": "Multan", "pakistan/punjab/sialkot": "Sialkot",
      "pakistan/punjab/rawalpindi": "Rawalpindi", "pakistan/islamabad/islamabad": "Islamabad", "india/punjab/amritsar": "Amritsar", "india/delhi/delhi": "Delhi"}
cities = {"Lahore": {"night1": rnd(m1), "night2": rnd(m2), "change_pct": rnd((m2 / m1 - 1) * 100), "station_links": len(ST)}}
for p, n in CN.items():
    c = CAP["cities"][p]; s = {a: v for a, _, v in c["h"] if v is not None}
    a = [s[h] for h in N1 if h in s]; b = [s[h] for h in N2 if h in s]
    assert len(a) == 14 and len(b) == 14, (n, len(a), len(b))
    cities[n] = {"night1": rnd(mean(a)), "night2": rnd(mean(b)), "change_pct": rnd((mean(b) / mean(a) - 1) * 100), "station_links": c["n"]}
for c in cities.values(): c["change"] = ("+" if c["change_pct"] > 0 else "\u2212" if c["change_pct"] < 0 else "") + str(abs(c["change_pct"])) + "%"
add("cities", "IQAir city figures on the two nights: mean PM2.5 over the hours from 7 pm to 8 am Pakistan time, micrograms per cubic metre",
    {"cities": cities, "rose": [n for n, c in cities.items() if c["change_pct"] >= 10], "fell": [n for n, c in cities.items() if c["change_pct"] <= -10],
     "about_same": [n for n, c in cities.items() if -10 < c["change_pct"] < 10]},
    "IQAir city pages, History, hourly, read 29 Nov 2026 at 18:38 PKT; data/iqair-2026-11-29T1837PKT.json",
    "Same 14 hours as for Lahore. Rose / fell = a change of 10% or more. Amritsar is a single feed; Indian government feeds on IQAir stayed flat while other sensors spiked in our Diwali report, so Amritsar and Delhi are shown for reference only.")

# ---------------------------------------------------------------- 6. Airport weather reports
def metar(st):
    out = []
    for r in csv.DictReader(open(os.path.join(DATA, "metar", st + ".csv"), encoding="utf-8")):
        m = r["metar"]; body = re.split(r" (?:BECMG|TEMPO|NOSIG|RMK)\b", m)[0] + " "
        t = D.datetime.strptime(r["valid"], "%Y-%m-%d %H:%M") + PKT
        w = re.search(r" (\d{3}|VRB)(\d{2,3})(?:G\d+)?KT ", body); v = re.search(r"KT (\d{4}) ", body)
        td = re.search(r" (M?\d{2})/(M?\d{2}) ", body)
        tc = None if not td else int(td.group(1).replace("M", "-"))
        if not w: continue
        out.append({"t": t, "kt": int(w.group(2)), "dir": None if w.group(1) == "VRB" or int(w.group(2)) == 0 else int(w.group(1)),
                    "vis": 9999 if " CAVOK " in body else int(v.group(1)) if v else None,
                    "fog": bool(re.search(r" (?:[A-Z]{2})?FG ", body)), "mist": " BR " in body, "smoke": " FU " in body, "haze": " HZ " in body,
                    "rain": bool(re.search(r" [-+]?(?:TS|SH)?(?:RA|DZ) ", body)),
                    "dew": None if not td else int(td.group(2).replace("M", "-")), "temp": tc, "raw": m})
    return out
AP = {"OPLA": "Lahore", "OPFA": "Faisalabad", "OPMT": "Multan", "OPST": "Sialkot", "VIAR": "Amritsar"}
M = {st: metar(st) for st in AP}
KMH = 1.852
def night(st, d):  # reports from 7 pm on day d up to, but not including, 9 am the next day: the same hours as the air figures
    a = D.datetime(2026, 11, d, 19); b = a + D.timedelta(hours=14)
    return [r for r in M[st] if a <= r["t"] < b]
NIGHTS = list(range(15, 29))
def nsum(st, d):
    rs = night(st, d); vis = [r["vis"] for r in rs if r["vis"] is not None]
    return {"reports": len(rs), "mean_kmh": r1(mean([r["kt"] for r in rs]) * KMH), "calm_pct": rnd(100 * sum(1 for r in rs if r["kt"] == 0) / len(rs)),
            "max_kmh": rnd(max(r["kt"] for r in rs) * KMH), "min_vis_m": min(vis) if vis else None, "fog_reports": sum(1 for r in rs if r["fog"]),
            "reports_vis_1000_or_less": sum(1 for r in rs if r["vis"] is not None and r["vis"] <= 1000), "rain_reports": sum(1 for r in rs if r["rain"]),
            "mean_temp_minus_dew_point_c": r1(mean([r["temp"] - r["dew"] for r in rs if r["temp"] is not None and r["dew"] is not None]))}
lah = {"%d-%d" % (d, d + 1): nsum("OPLA", d) for d in NIGHTS}
assert all(v["reports"] >= 24 for v in lah.values()), lah
order = sorted(lah, key=lambda k: lah[k]["mean_kmh"])
fog_nights = [k for k in lah if lah[k]["fog_reports"]]
assert fog_nights == ["27-28", "28-29"] and sum(v["rain_reports"] for v in lah.values()) == 0
def aft(st, d, key):  # noon to 5 pm
    v = [r[key] for r in M[st] if D.datetime(2026, 11, d, 12) <= r["t"] <= D.datetime(2026, 11, d, 17) and r[key] is not None]
    return v
days = {str(d): {"afternoon_mean_kmh": r1(mean(aft("OPLA", d, "kt")) * KMH), "afternoon_dew_point_c": r1(mean(aft("OPLA", d, "dew"))),
                 "afternoon_max_vis_m": max(aft("OPLA", d, "vis")), "reports_all_day": sum(1 for r in M["OPLA"] if r["t"].date() == D.date(2026, 11, d)),
                 "day_mean_kmh": r1(mean([r["kt"] for r in M["OPLA"] if r["t"].date() == D.date(2026, 11, d)]) * KMH)} for d in range(16, 30)}
aft_rank = sorted(range(16, 29), key=lambda d: days[str(d)]["afternoon_mean_kmh"])
assert set(aft_rank[:3]) == {21, 27, 28}   # "two of the three weakest afternoons"
allrep = [r for r in M["OPLA"] if D.datetime(2026, 11, 15, 19) <= r["t"] < D.datetime(2026, 11, 29, 9)]
others = {AP[st]: {"27-28": nsum(st, 27), "28-29": nsum(st, 28)} for st in AP if st != "OPLA"}
dews = [days[str(d)]["afternoon_dew_point_c"] for d in range(16, 29)]
add("airport", "Lahore airport weather reports: wind, visibility and fog on the 14 nights from 15-16 to 28-29 Nov 2026 (7 pm to 9 am Pakistan time), and afternoons (noon to 5 pm)",
    {"nights": lah, "night_27_28": lah["27-28"], "night_28_29": lah["28-29"],
     "nights_mean_kmh_min": min(v["mean_kmh"] for v in lah.values()), "nights_mean_kmh_max": max(v["mean_kmh"] for v in lah.values()),
     "nights_under_5_kmh": sum(1 for v in lah.values() if v["mean_kmh"] < 5), "n_nights": len(lah),
     "rank_27_28_calmest": order.index("27-28") + 1, "rank_28_29_calmest": order.index("28-29") + 1,
     "mean_kmh_nights_15_to_25": r1(mean([lah["%d-%d" % (d, d + 1)]["mean_kmh"] for d in range(15, 25)])),
     "mean_kmh_last_four_nights": r1(mean([lah["%d-%d" % (d, d + 1)]["mean_kmh"] for d in range(25, 29)])),
     "fog_nights": fog_nights, "fog_reports_before_27_28": sum(lah["%d-%d" % (d, d + 1)]["fog_reports"] for d in range(15, 27)),
     "rain_reports_all_nights": sum(v["rain_reports"] for v in lah.values()),
     "strongest_wind_any_night_report_kmh": rnd(max(r["kt"] for d in NIGHTS for r in night("OPLA", d)) * KMH),
     "fog_report_times": [r["t"].strftime("%Y-%m-%d %H:%M") for r in M["OPLA"] if r["fog"]], "first_report_pkt": M["OPLA"][0]["t"].strftime("%Y-%m-%d %H:%M"),
     "lowest_vis_before_27_28": min(lah["%d-%d" % (d, d + 1)]["min_vis_m"] for d in range(15, 27)),
     "days": days, "dew_28": days["28"]["afternoon_dew_point_c"], "dew_29": days["29"]["afternoon_dew_point_c"],
     "dew_16_to_28_min": min(dews), "dew_16_to_28_max": max(dews),
     "afternoon_kmh_28": days["28"]["afternoon_mean_kmh"], "afternoon_kmh_29": days["29"]["afternoon_mean_kmh"],
     "other_airports": others},
    "Airport METAR reports via Iowa Environmental Mesonet (mesonet.agron.iastate.edu), fetched 29 Nov 2026 about 18:45 PKT; data/metar/",
    "Half-hourly reports. Wind in knots converted to km/h (x 1.852), calm counted as zero. Visibility is the prevailing visibility group; fog = a report whose present-weather group is FG. Only the part of each report before the trend forecast (BECMG, TEMPO, NOSIG) is read. An airport report describes one place.")

# ---------------------------------------------------------------- 7. Fires within 250 km of Lahore
LAT, LON = 31.5497, 74.3436
def km(a, b):
    p = math.pi / 180; x = math.sin((a - LAT) * p / 2) ** 2 + math.cos(LAT * p) * math.cos(a * p) * math.sin((b - LON) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))
fires = {}
for f in sorted(glob.glob(os.path.join(DATA, "day-summaries", "2026-*.json"))):
    j = json.load(open(f, encoding="utf-8")); F = j["fields"]; sp = [dict(zip(F, s)) for s in j["spots_within_250km_of_lahore"]]
    assert all(km(s["lat"], s["lon"]) <= 250 for s in sp)
    st = j["summary"]["states"]; g = lambda k: st.get(k, [0])[0]
    fires[j["date"]] = {"within_250km": len(sp), "within_100km": sum(1 for s in sp if km(s["lat"], s["lon"]) <= 100),
                        "crop_within_250km": sum(1 for s in sp if s["kind"] == "crop"),
                        "pk_punjab": g("PK|Punjab"), "in_punjab": g("IN|Punjab"), "two_punjabs": g("PK|Punjab") + g("IN|Punjab")}
FD = sorted(fires); assert FD[0] == "2026-11-01" and FD[-1] == "2026-11-29" and len(FD) == 29
FULL = FD[:-1]   # 29 Nov had no detections after 1:47 pm at retrieval (the mid-afternoon pass was missing), so it is not ranked or averaged
byn = sorted(FULL, key=lambda k: fires[k]["within_250km"])
assert byn[:2] == ["2026-11-27", "2026-11-28"]
rng = lambda a, b, key: [fires["2026-11-%02d" % d][key] for d in range(a, b + 1)]
last29 = max(D.datetime.utcfromtimestamp(sp[json.load(open(os.path.join(DATA, "day-summaries", "2026-11-29.json")))["fields"].index("t")] / 1000) + PKT
             for sp in json.load(open(os.path.join(DATA, "day-summaries", "2026-11-29.json")))["spots_within_250km_of_lahore"])
assert last29.hour < 14
add("fires", "Satellite fire spots within 250 km of Lahore (31.5497 N, 74.3436 E) per Pakistan-time day, 1 to 29 Nov 2026, all satellites",
    {"days": fires, "d27": fires["2026-11-27"]["within_250km"], "d28": fires["2026-11-28"]["within_250km"], "d29_so_far": fires["2026-11-29"]["within_250km"],
     "d29_last_detection_pkt": last29.strftime("%H:%M"), "n_full_days": len(FULL),
     "mean_1_to_20": rnd(mean(rng(1, 20, "within_250km"))), "mean_21_to_26": rnd(mean(rng(21, 26, "within_250km"))), "mean_27_to_28": rnd(mean(rng(27, 28, "within_250km"))),
     "highest_day": max(FULL, key=lambda k: fires[k]["within_250km"]), "highest": max(fires[k]["within_250km"] for k in FULL),
     "two_lowest_days": byn[:2], "third_lowest": fires[byn[2]]["within_250km"], "third_lowest_day": byn[2],
     "fall_from_1_20_mean_pct": rnd((1 - mean(rng(27, 28, "within_250km")) / mean(rng(1, 20, "within_250km"))) * 100),
     "within_100km_27": fires["2026-11-27"]["within_100km"], "within_100km_28": fires["2026-11-28"]["within_100km"],
     "within_100km_mean_1_to_20": rnd(mean(rng(1, 20, "within_100km"))),
     "whole_in_punjab_27": fires["2026-11-27"]["in_punjab"], "whole_in_punjab_28": fires["2026-11-28"]["in_punjab"], "whole_in_punjab_mean_1_to_20": rnd(mean(rng(1, 20, "in_punjab"))),
     "whole_pk_punjab_27": fires["2026-11-27"]["pk_punjab"], "whole_pk_punjab_28": fires["2026-11-28"]["pk_punjab"], "whole_pk_punjab_mean_1_to_20": rnd(mean(rng(1, 20, "pk_punjab"))),
     "crop_share_27_28_pct": rnd(100 * sum(rng(27, 28, "crop_within_250km")) / sum(rng(27, 28, "within_250km")))},
    "NASA FIRMS VIIRS and MODIS detections merged by HamariHawa's daily archive (hamarihawa.org/api/day), retrieved 29 Nov 2026 at 18:52 PKT by fetch_days.py; data/day-summaries/ (each file keeps the day's summary and the spots within 250 km of Lahore)",
    "Great-circle distance from the city centre point the site uses for Lahore. 'Whole' province figures are the archive's totals for all of Pakistani Punjab and all of Indian Punjab, not only the part within 250 km. Fire spots are satellite heat detections of every kind; the archive labels those on farmland as crop. Near-real-time data: 29 Nov was incomplete at retrieval and the latest days can still change. Satellites pass a few times a day and cannot see fires through cloud or thick fog, and small fires are missed.")

# ---------------------------------------------------------------- 7b. Does the daily air follow the fires or the afternoon wind?
def corr(a, b):
    ma, mb = mean(a), mean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
WD = list(range(16, 29))
tab = [{"date": "2026-11-%d" % d, "pm25": r1(DAILY["2026-11-%d" % d]), "pm25_r": rnd(DAILY["2026-11-%d" % d]), "afternoon_wind_kmh": days[str(d)]["afternoon_mean_kmh"], "fires_250km": fires["2026-11-%d" % d]["within_250km"]} for d in WD]
calm = [t for t in tab if t["afternoon_wind_kmh"] < 5]; breezy = [t for t in tab if t["afternoon_wind_kmh"] >= 7]
c_w = corr([t["afternoon_wind_kmh"] for t in tab], [t["pm25"] for t in tab]); c_f = corr([t["fires_250km"] for t in tab], [t["pm25"] for t in tab])
c_fw = corr([t["fires_250km"] for t in tab], [t["afternoon_wind_kmh"] for t in tab])
FD19 = ["2026-11-%02d" % d for d in range(1, 29)]
c_f19 = corr([fires[k]["within_250km"] for k in FD19], [DAILY[k] for k in FD19])
assert c_w < -0.6 and c_f < 0 and c_fw > 0.5
assert [t["date"][-2:] for t in calm] == ["21", "27", "28"] and len(breezy) == 5
add("wind_air", "Lahore, 16 to 28 Nov 2026, day by day: IQAir's daily PM2.5, the mean wind at the airport from noon to 5 pm, and fire spots within 250 km",
    {"days": tab, "n_days": len(tab), "corr_afternoon_wind_pm25": round(c_w, 2), "corr_fires_pm25": round(c_f, 2), "corr_fires_afternoon_wind": round(c_fw, 2), "corr_fires_pm25_1_to_28": round(c_f19, 2), "n_days_1_to_28": len(FD19),
     "calm_days": [t["date"] for t in calm], "calm_days_n": len(calm), "calm_days_mean_pm25": rnd(mean([t["pm25"] for t in calm])),
     "breezy_days": [t["date"] for t in breezy], "breezy_days_n": len(breezy), "breezy_days_mean_pm25": rnd(mean([t["pm25"] for t in breezy])),
     "calm_threshold_kmh": 5, "breezy_threshold_kmh": 7,
     "wind_min": min(t["afternoon_wind_kmh"] for t in tab), "wind_max": max(t["afternoon_wind_kmh"] for t in tab),
     "d21_wind": days["21"]["afternoon_mean_kmh"], "d21_pm25": rnd(DAILY["2026-11-21"]), "d21_fires": fires["2026-11-21"]["within_250km"],
     "d17_wind": days["17"]["afternoon_mean_kmh"], "d17_pm25": rnd(DAILY["2026-11-17"]), "d16_fires": fires["2026-11-16"]["within_250km"], "d16_pm25": rnd(DAILY["2026-11-16"]), "d16_wind": days["16"]["afternoon_mean_kmh"]},
    "IQAir daily figures (entry lahore_days), Lahore airport reports (entry airport), fire spots (entry fires)",
    "Pearson correlation across the days. Thirteen days is a short run and the three series are not independent from day to day; a correlation is not a cause. IQAir's day runs from 5 am to 5 am Pakistan time, the fire count from midnight to midnight.")

# ---------------------------------------------------------------- 8. The forecast as it stood at 4:51 pm on 29 Nov
AQ = json.load(open(os.path.join(DATA, "forecast", "cams-2026-11-29T1651PKT.json"))); WX = json.load(open(os.path.join(DATA, "forecast", "wx-2026-11-29T1651PKT.json")))
MODELS = ["ecmwf_ifs025", "gfs_seamless", "icon_seamless"]; TODAY = D.date(2026, 11, 29)
pmd = {}
for t, v in zip(AQ["hourly"]["time"], AQ["hourly"]["pm2_5"]):
    if v is not None: pmd.setdefault(t[:10], []).append(v)
daypm = lambda k: mean(pmd[k]) if len(pmd.get(k, [])) >= 20 else None
past = [daypm(str(TODAY - D.timedelta(i))) for i in range(1, 8)]; base = mean(past)
hrs = {}
for i, t in enumerate(WX["hourly"]["time"]):
    if 10 <= int(t[11:13]) <= 17: hrs.setdefault(t[:10], []).append(i)
def vc(k):
    b, w = WX["hourly"]["boundary_layer_height_gfs_seamless"], WX["hourly"]["wind_speed_10m_gfs_seamless"]
    v = [b[i] * w[i] / 3.6 for i in hrs.get(k, []) if b[i] is not None and w[i] is not None]
    return max(v) if v else None
pastvc = [vc(str(TODAY - D.timedelta(i))) for i in range(1, 8)]; vcbase = statistics.median(pastvc)
fc = {}
for i in range(0, 11):
    k = str(TODAY + D.timedelta(i)); j = WX["daily"]["time"].index(k)
    rain = {m: WX["daily"]["precipitation_sum_" + m][j] for m in MODELS}; wind = [WX["daily"]["wind_speed_10m_max_" + m][j] for m in MODELS]
    rr = [x for x in rain.values() if x is not None]; ww = [x for x in wind if x is not None]
    p = daypm(k); v = vc(k)
    fc[k] = {"cams_pm25": None if p is None else rnd(p), "cams_ratio_to_past_week": None if p is None else round(p / base + 1e-9, 2),
             "cams_pct_vs_past_week": None if p is None else "+%d%%" % rnd((p / base - 1) * 100),
             "rain_mm": {m.split("_")[0]: x for m, x in rain.items()}, "models_with_rain": len(rr), "models_2mm_or_more": sum(1 for x in rr if x >= 2),
             "rain_majority": sum(1 for x in rr if x >= 2) * 2 > len(rr), "wind_max_kmh_median": r1(statistics.median(ww)),
             "ventilation_m2s": None if v is None else rnd(v)}
F10 = [str(TODAY + D.timedelta(i)) for i in range(0, 10)]  # the widget's ten days
air_days = [k for k in F10 if fc[k]["cams_ratio_to_past_week"] is not None]
assert air_days == F10[:5]
assert not any(fc[k]["cams_ratio_to_past_week"] <= 0.7 for k in air_days)
assert not any(fc[k]["rain_majority"] for k in F10) and not any(fc[k]["wind_max_kmh_median"] >= 20 for k in F10)
need_vc = max(6000, 1.5 * vcbase)
assert not any((fc[k]["ventilation_m2s"] or 0) >= need_vc for k in F10)
wet = [k for k in F10 if fc[k]["models_2mm_or_more"]]
pv = {str(TODAY - D.timedelta(i)): rnd(vc(str(TODAY - D.timedelta(i)))) for i in range(1, 8)}
cams_past = {str(TODAY - D.timedelta(i)): rnd(daypm(str(TODAY - D.timedelta(i)))) for i in range(1, 8)}
add("forecast", "What the weather and air-quality models showed for Lahore for the ten days from 29 Nov to 8 Dec 2026, as fetched at 4:51 pm on 29 Nov, set against the rules of the site's 'Breathe again' forecast",
    {"days": fc, "cams_past_week_mean": rnd(base), "cams_past_week_days": cams_past,
     "cams_ratio_min": min(fc[k]["cams_ratio_to_past_week"] for k in air_days), "cams_ratio_min_day": min(air_days, key=lambda k: fc[k]["cams_ratio_to_past_week"]),
     "cams_ratio_max": max(fc[k]["cams_ratio_to_past_week"] for k in air_days), "cams_ratio_max_day": max(air_days, key=lambda k: fc[k]["cams_ratio_to_past_week"]),
     "cams_pct_above_min": rnd((min(fc[k]["cams_ratio_to_past_week"] for k in air_days) - 1) * 100), "cams_pct_above_max": rnd((max(fc[k]["cams_ratio_to_past_week"] for k in air_days) - 1) * 100),
     "cams_last_day": air_days[-1], "break_rule_ratio": 0.7, "days_meeting_any_rule": 0,
     "days_any_model_2mm": wet, "wind_max_kmh_highest_median": max(fc[k]["wind_max_kmh_median"] for k in F10), "wind_rule_kmh": 20,
     "wind_max_kmh_highest_any_model": r1(max(x for k in F10 for m in MODELS for x in [WX["daily"]["wind_speed_10m_max_" + m][WX["daily"]["time"].index(k)]] if x is not None)),
     "ventilation_past_week": pv, "ventilation_27": pv["2026-11-27"], "ventilation_28": pv["2026-11-28"],
     "ventilation_22_to_24_min": min(pv["2026-11-%d" % d] for d in (22, 23, 24)), "ventilation_22_to_24_max": max(pv["2026-11-%d" % d] for d in (22, 23, 24)),
     "ventilation_past_week_median": rnd(vcbase), "ventilation_rule": rnd(need_vc),
     "ventilation_highest_next_10": max(fc[k]["ventilation_m2s"] for k in F10), "ventilation_highest_day": max(F10, key=lambda k: fc[k]["ventilation_m2s"]),
     "ventilation_03_dec": fc["2026-12-03"]["ventilation_m2s"],
     "cams_23": cams_past["2026-11-23"], "cams_24": cams_past["2026-11-24"], "iqair_23": rnd(CAP and {r[0]: r[2] for r in CAP["lahore"]["daily"]}["2026-11-23"]),
     "iqair_24": rnd({r[0]: r[2] for r in CAP["lahore"]["daily"]}["2026-11-24"]), "cams_28": cams_past["2026-11-28"], "iqair_28": rnd(DAILY["2026-11-28"])},
    "Open-Meteo: Copernicus CAMS PM2.5 (air-quality API) and ECMWF IFS, NOAA GFS and DWD ICON forecasts (forecast API), fetched 29 Nov 2026 at 16:51 PKT; data/forecast/",
    "The widget's rules (site/public/breathe.js): a break is a day CAMS puts at 0.7 or less of its own mean of the past seven days; beyond CAMS's horizon, rain of 2 mm or more in a majority of the models that reach the day, or a median daily maximum wind of 20 km/h or more, or afternoon ventilation (GFS mixing-layer height x wind, highest hour from 10 am to 5 pm) of at least 6,000 m2/s and 1.5 times the past week's median. These are model outputs, not measurements; the series for past days is the model's own latest analysis, not what was forecast at the time.")

# ---------------------------------------------------------------- 9. What officials did and said (from news reports we read)
add("official", "Official action and statements reported in the days covered",
    {"psca_week": {"violations": 2223, "fines": 1028, "warnings": 787, "smoke_vehicles": 831, "lahore_vehicle_echallans": 333, "uncovered_material_vehicles": 1026,
                   "barbecue_chimney_smoke": 137, "kiln_smoke_incidents": 23, "waste_burning_incidents": 36, "construction_site_violations": 168},
     "motorway": "M4 closed between Faisalabad and Pindi Bhattian early on 29 Nov because of dense fog",
     "school_trips_km": 50},
    "Dawn, 23 Nov 2026, 'PSCA intensifies operation against smog and air pollution' (dawn.com/news/2046417); Arab News Pakistan, 29 Nov 2026 (motorway police statement); Daily Pakistan, 28 Nov 2026 (School Education Department notification)",
    "Figures as reported by the newspapers from official spokespersons, for the seven days before 23 Nov, across Punjab unless marked Lahore. We read the three articles in full on 29 Nov 2026 (the report uses the first two); we have not seen the notifications themselves. The categories listed do not add up to the total.")

# ---------------------------------------------------------------- 10. The day by the clock (the explainer at the top of the page)
H = lambda d, hh: PM[hr(11, d, hh)]
sat_school = mean([H(28, 7), H(28, 8)]); sun_school = mean([H(29, 7), H(29, 8)])
ev1 = (H(27, 23) - H(27, 17)) / 6; ev2 = (H(28, 23) - H(28, 17)) / 6
late2 = [PM[h] for h in range(hr(11, 28, 23), hr(11, 29, 8) + 1)]
assert all(PM[h + 1] > PM[h] for h in range(hr(11, 27, 17), hr(11, 28, 7)))            # the first night rose every hour until 7 am
assert all(PM[h + 1] < PM[h] for h in range(hr(11, 28, 8), hr(11, 28, 14)))            # Saturday fell every hour from 8 am to 2 pm
assert all(PM[h + 1] < PM[h] for h in range(hr(11, 29, 8), hr(11, 29, 15)))            # Sunday fell every hour from 8 am to 3 pm
assert H(28, 7) == p1[1] and H(28, 8) < H(28, 7) and H(29, 8) < H(29, 7)                 # both days turn down at 8 am
assert all(PM[h + 1] > PM[h] for h in range(hr(11, 28, 14), hr(11, 28, 17)))            # Saturday's rise began at 3 pm, before sunset
assert rnd(min(late2)) == rnd(H(29, 5)) and H(29, 9) < min(late2)                        # "for 10 hours, until 9 am"
add("clock", "The same two days read by the clock: IQAir's hourly PM2.5 city figure for Lahore at the moments the explainer describes, micrograms per cubic metre",
    {"low_sat": rnd(l28[1]), "low_sun": rnd(l29[1]), "low_sat_times_who": rnd(l28[1] / 15), "low_sun_times_who": rnd(l29[1] / 15),
     "at_1700_fri": rnd(H(27, 17)), "at_2300_fri": rnd(H(27, 23)), "at_1700_sat": rnd(H(28, 17)), "at_2300_sat": rnd(H(28, 23)),
     "evening_rise_per_hour_fri": rnd(ev1), "evening_rise_per_hour_sat": rnd(ev2),
     "night2_2300_to_0800_min": rnd(min(late2)), "night2_2300_to_0800_max": rnd(max(late2)), "night2_2300_to_0800_hours": len(late2),
     "at_0700_sat": rnd(H(28, 7)), "at_0800_sat": rnd(H(28, 8)), "at_0700_sun": rnd(H(29, 7)), "at_0800_sun": rnd(H(29, 8)),
     "school_hours_sat": rnd(sat_school), "school_hours_sun": rnd(sun_school),
     "school_over_low_sat": r1(sat_school / l28[1]), "school_over_low_sun": r1(sun_school / l29[1]),
     "morning_fall_sat_pct": rnd((1 - l28[1] / H(28, 8)) * 100), "morning_fall_sun_pct": rnd((1 - l29[1] / H(29, 8)) * 100),
     "added_night1": rnd(p1[1] - H(27, 17)), "added_night2": rnd(p2[1] - l28[1]), "added_night2_from_1700": rnd(p2[1] - H(28, 17)),
     "at_0200_sun": rnd(H(29, 2)), "at_0500_sun": rnd(H(29, 5)), "rise_before_1700_sat": rnd(H(28, 17) - l28[1]),
     "sunset_pkt": "about 5:00 pm", "sunrise_pkt": "about 6:45 am", "weekdays": {"2026-11-27": "Friday", "2026-11-28": "Saturday", "2026-11-29": "Sunday"}},
    "IQAir Lahore city page (entry lahore_hours)",
    "School hours = the mean of the hours from 7 am and 8 am. Evening rise per hour = (11 pm figure - 5 pm figure) / 6, an average: single hours ranged from -4 to +27. added_night1 = the first night's highest hour minus the 5 pm figure before it; our record starts at 5 pm on 27 Nov, so that day's afternoon low is not known. added_night2 = the second night's highest hour minus the lowest hour of the afternoon before it; added_night2_from_1700 = the same from the 5 pm figure, the like-for-like comparison with the first night. Morning fall = from the 8 am figure to the afternoon's lowest hour. Both mornings fell on a weekend, so no school run was measured; the figures say what the air was at those hours. Sunrise and sunset for Lahore in late November are approximate clock times, not from a data file.")

# ---------------------------------------------------------------- 11. The lid: the weather model's mixing-layer height
GH = json.load(open(os.path.join(DATA, "forecast", "gfs-hourly-2026-11-29T1651PKT.json")))["hourly"]
blh = {t: v for t, v in zip(GH["time"], GH["boundary_layer_height"]) if v is not None}
def bl(day, hours): return [blh["2026-11-%d T%02d:00".replace(" ", "") % (day, h)] for h in hours]
aft_peak = {d: max(bl(d, range(10, 18))) for d in (26, 27, 28, 29)}
night_vals = bl(27, range(18, 24)) + bl(28, range(0, 8)) + bl(28, range(18, 24)) + bl(29, range(0, 8))
peak_hour = {d: max(range(10, 18), key=lambda h: blh["2026-11-%dT%02d:00" % (d, h)]) for d in (27, 28, 29)}
assert max(night_vals) < 100 and all(900 <= v <= 1300 for v in aft_peak.values()) and all(h in (14, 15) for h in peak_hour.values())
assert all(blh["2026-11-%dT17:00" % d] < 100 for d in (27, 28, 29)) and all(blh["2026-11-%dT09:00" % d] > 100 for d in (28, 29))
add("lid", "The GFS weather model's height of the mixing layer over Lahore (the 'lid'), metres above the ground, 26 to 29 Nov 2026",
    {"afternoon_peak_m": aft_peak, "afternoon_peak_28": rnd(aft_peak[28]), "afternoon_peak_hour_28": peak_hour[28],
     "night_max_m": rnd(max(night_vals)), "night_hours_checked": len(night_vals), "night_below_m": 100,
     "at_1700_m": {d: rnd(blh["2026-11-%dT17:00" % d]) for d in (27, 28, 29)}, "at_0900_m": {d: rnd(blh["2026-11-%dT09:00" % d]) for d in (28, 29)},
     "peak_22": rnd(max(v for t, v in zip(WX["hourly"]["time"], WX["hourly"]["boundary_layer_height_gfs_seamless"]) if t[:10] == "2026-11-22" and v is not None)),
     "hours_28": {t[11:16]: rnd(v) for t, v in blh.items() if t[:10] == "2026-11-28"},
     "hours": {k: rnd(blh[k.replace(" ", "T")]) for k in (clock(h) for h in sorted(PM))}},
    "Open-Meteo, NOAA GFS boundary_layer_height at 31.55 N, 74.34 E, fetched 29 Nov 2026 at 16:51 PKT; data/forecast/gfs-hourly-2026-11-29T1651PKT.json",
    "A model's estimate, not a measurement: nobody measures this height over Lahore. The model's night values (10 to 30 m) sit at its lower limit, so the text says only 'under 100 m'. Past hours are the model's own latest analysis.")

# ---------------------------------------------------------------- 12. Area by area
def nice(k):
    w = [x for x in k.split("-") if x not in ("lhe",)]
    return " ".join(x.upper() if x in ("dha", "gt", "cd", "ieee", "umt", "wwf", "las", "arc", "arm", "vts", "hc", "hbfc", "gcu", "cerp", "ada", "rd") or len(x) == 1 else x.capitalize() for x in w).replace(" RD", " Rd")
areas = []
for k, st in ST.items():
    n2 = [st["h"][h] for h in N2 if h in st["h"]]; a2 = [st["h"][h] for h in A29 if h in st["h"]]; sc = [st["h"][h] for h in (hr(11, 29, 7), hr(11, 29, 8)) if h in st["h"]]
    if len(n2) >= NEED and len(a2) >= 5:
        areas.append({"station": k, "name": nice(k), "operator": st["from"], "night_mean": rnd(mean(n2)), "night_peak": rnd(max(n2)), "afternoon_low": rnd(min(a2)),
                      "morning_7_8": None if not sc else rnd(mean(sc)), "morning_hours_read": len(sc), "night_over_afternoon": r1(mean(n2) / min(a2)), "night_over_afternoon_mean": mean(n2) / mean(a2)})
areas.sort(key=lambda a: a["name"].lower())
ratios = sorted(a["night_over_afternoon"] for a in areas)
rm = sorted(a["night_over_afternoon_mean"] for a in areas); assert rm[0] > 1
for a in areas: a["night_over_afternoon_mean"] = r1(a["night_over_afternoon_mean"])
add("areas", "Each Lahore station on the night of 28-29 Nov (7 pm to 8 am) and the afternoon of 29 Nov (10 am to 5 pm), PM2.5 in micrograms per cubic metre",
    {"n": len(areas), "rows": areas, "all_night_above_afternoon_low": sum(1 for a in areas if a["night_mean"] > a["afternoon_low"]),
     "ratio_median": statistics.median(ratios), "ratio_vs_afternoon_mean_median": r1(statistics.median(rm)), "ratio_vs_afternoon_mean_min": math.floor(rm[0] * 100 + 0.5) / 100, "morning_single_hour_rows": sum(1 for a in areas if a["morning_hours_read"] == 1), "ratio_min": ratios[0], "ratio_max": ratios[-1],
     "night_mean_min": min(a["night_mean"] for a in areas), "night_mean_max": max(a["night_mean"] for a in areas),
     "afternoon_low_min": min(a["afternoon_low"] for a in areas), "afternoon_low_max": max(a["afternoon_low"] for a in areas)},
    "IQAir station pages (entry stations)",
    "A station is listed if it has at least 11 of the 14 night hours and at least 5 of the 8 afternoon hours. Names are made from the station's address on IQAir. Readings as displayed, not independently checked; a single sensor can be wrong, and some government stations repeat values.")

json.dump({"report": "A winter night in Lahore, hour by hour", "published": "2026-11-30", "version": "2026-11-30a",
           "note": "One entry per claim. Values are computed by scripts/reports/lahore-still-air-nov-2026/analysis/build_evidence.py from the files in its data/ folder.",
           "evidence": E}, open(os.path.join(OUT, "data.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"lahore_pm25": {clock(h): PM[h] for h in sorted(PM)}, "daily_pm25": DAILY, "fires_250km": {k: fires[k]["within_250km"] for k in FULL},
           "night_wind_kmh": {k: v["mean_kmh"] for k, v in lah.items()}}, open(os.path.join(DATA, "series.json"), "w"))
V = {e["id"]: e["value"] for e in E}
for k in ("lahore_days", "wind_air"):
    v = dict(V[k]); [v.pop(x, None) for x in ("hours", "days", "rows", "nights", "other_airports", "cams_past_week_days", "ventilation_past_week")]
    print(k, json.dumps(v)[:1600]); print()
