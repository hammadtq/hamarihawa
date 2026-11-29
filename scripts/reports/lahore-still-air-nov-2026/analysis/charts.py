# Charts for the still-air report. python3 charts.py [en|ur|hi]   (run build_evidence.py first)
# Writes lahore and fires-air charts into site/public/report/lahore-still-air-nov-2026/ (name.svg for English,
# name.ur.svg / name.hi.svg). Labels go through T(); translations are in strings.<lang>.json, keyed by the English text.
import json, os, sys, datetime as D
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "..", "site", "public", "report", "lahore-still-air-nov-2026")
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
_S = {} if LANG == "en" else json.load(open(os.path.join(HERE, f"strings.{LANG}.json"), encoding="utf-8"))
MISSING = []
def T(s, **k):
    t = s if LANG == "en" else _S.get(s)
    if t is None: MISSING.append(s); t = s
    t = t.format(**k) if k else t
    return f"⁧{t}⁩" if LANG == "ur" else t  # isolate Urdu runs as right-to-left
FONT = {"en": "Helvetica, Arial, sans-serif",
        "ur": "'Noto Naskh Arabic', 'Geeza Pro', Tahoma, Arial, sans-serif",
        "hi": "'Noto Sans Devanagari', 'Kohinoor Devanagari', Mangal, 'Nirmala UI', Arial, sans-serif"}[LANG]
SUFFIX = "" if LANG == "en" else "." + LANG
INK, INK3, HAIR, FIRE, PKC, INC, BAND = "#1d1d1b", "#7c7c80", "#eeeeee", "#d62d20", "#2f5d8a", "#e8a29b", "#eef1f5"
EV = {e["id"]: e["value"] for e in json.load(open(os.path.join(OUT, "data.json"), encoding="utf-8"))["evidence"]}
S = json.load(open(os.path.join(HERE, "data", "series.json")))
def day(d): return T("{d} Nov", d=d)
def save(n, parts):
    if MISSING: sys.exit(f"{n}: missing {LANG} strings: {sorted(set(MISSING))}")
    open(os.path.join(OUT, n + SUFFIX + ".svg"), "w", encoding="utf-8").write("\n".join(parts))
def head(W, H, label, title, sub, **k):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{FONT}" role="img" aria-label="{T(label, **k).strip(chr(0x2067) + chr(0x2069))}">',
            '<rect width="100%" height="100%" fill="#fff"/>',
            f'<text x="16" y="20" font-size="14" font-weight="700" fill="{INK}">{T(title, **k)}</text>',
            f'<text x="16" y="36" font-size="10.5" fill="{INK3}">{T(sub)}</text>']

# 1. Lahore, hour by hour, 5 pm on 27 Nov to 5 pm on 29 Nov.
L = {D.datetime.strptime(t, "%Y-%m-%d %H:%M"): v for t, v in S["lahore_pm25"].items()}
LH = EV["lahore_hours"]; ts = sorted(L); n = len(ts)
W, Hh, l, r, top, h = 720, 342, 46, 16, 62, 212
o = head(W, Hh, "Lahore’s hourly PM2.5 city figure on IQAir from 5 pm on 27 November to 5 pm on 29 November 2026: {a} at the start, {b} at 7 am on 28 November, {c} at the lowest hour that afternoon, {d} at 2 am on 29 November and {e} at the lowest hour that afternoon",
         "Lahore: {a} to {d} in {n} hours, and Saturday afternoon did not clear it",
         "IQAir city figure (median of stations), PM2.5 in µg/m³, each hour from 5 pm on 27 Nov to 5 pm on 29 Nov 2026, Pakistan time",
         a=LH["at_1700_27_r"], b=LH["night1_peak"], c=LH["afternoon_low_28"], d=LH["night2_peak"], e=LH["afternoon_low_29"], n=LH["rise_1700_27_to_peak_29_hours"])
ymax = 400; y = lambda v: top + h - v / ymax * h; bw = (W - l - r) / n; labels = []
def isnight(t): return t.hour >= 19 or t.hour <= 8
i = 0
while i < n:  # shade the two nights (7 pm to 8 am)
    if isnight(ts[i]):
        j = i
        while j + 1 < n and isnight(ts[j + 1]): j += 1
        o.append(f'<rect x="{l+i*bw:.1f}" y="{top}" width="{(j-i+1)*bw:.1f}" height="{h}" fill="{BAND}"/>')
        o.append(f'<text x="{l+(i+j+1)/2*bw:.1f}" y="{top+11}" font-size="10" text-anchor="middle" fill="{PKC}">{T("night of {a}–{b} Nov", a=ts[i].day, b=ts[i].day + 1)}</text>')
        i = j + 1
    else: i += 1
for g in (100, 200, 300):
    o.append(f'<line x1="{l}" x2="{W-r}" y1="{y(g):.1f}" y2="{y(g):.1f}" stroke="{HAIR}"/><text x="{l-6}" y="{y(g)+3:.1f}" font-size="9.5" text-anchor="end" fill="{INK3}">{g}</text>')
marks = {D.datetime(2026, 11, 27, 17): "start", D.datetime.strptime(LH["night1_peak_time"], "%Y-%m-%d %H:%M"): "middle",
         D.datetime.strptime(LH["afternoon_low_28_time"], "%Y-%m-%d %H:%M"): "middle", D.datetime.strptime(LH["night2_peak_time"], "%Y-%m-%d %H:%M"): "middle",
         D.datetime.strptime(LH["afternoon_low_29_time"], "%Y-%m-%d %H:%M"): "middle"}
for i, t in enumerate(ts):
    v = L[t]; x = l + i * bw
    o.append(f'<rect x="{x+0.7:.1f}" y="{y(v):.1f}" width="{bw-1.4:.1f}" height="{top+h-y(v):.1f}" fill="{FIRE if isnight(t) else INC}" rx="1"/>')
    if t in marks: labels.append(f'<text x="{x+(0 if marks[t] == "start" else bw/2):.1f}" y="{y(v)-5:.1f}" font-size="11" font-weight="700" text-anchor="{marks[t]}" fill="{INK}">{int(v + 0.5)}</text>')
    if t.hour in (0, 12):
        o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top+h}" y2="{top+h+3}" stroke="{INK3}"/><text x="{x:.1f}" y="{top+h+13}" font-size="9.5" text-anchor="middle" fill="{INK3}">{T("midnight") if t.hour == 0 else T("noon")}</text>')
    if t.hour == 12: o.append(f'<text x="{x:.1f}" y="{top+h+26}" font-size="10" font-weight="700" text-anchor="middle" fill="{INK}">{day(t.day)}</text>')
o += labels
o.append(f'<rect x="{W-r-250}" y="44" width="10" height="10" fill="{FIRE}"/><text x="{W-r-236}" y="53" font-size="10" fill="{INK}">{T("7 pm to 8 am")}</text>')
o.append(f'<rect x="{W-r-130}" y="44" width="10" height="10" fill="{INC}"/><text x="{W-r-116}" y="53" font-size="10" fill="{INK}">{T("9 am to 6 pm")}</text>')
o.append(f'<text x="16" y="{Hh-20}" font-size="9" fill="{INK3}">{T("IQAir hourly city figure, read on 29 Nov; IQAir revises some hours after first showing them.")}</text>')
o.append(f'<text x="16" y="{Hh-8}" font-size="9" fill="{INK3}">{T("The WHO guideline for a day is 15 µg/m³. HamariHawa")}</text>')
o.append("</svg>"); save("lahore", o)

# 2. Fires within 250 km (bars) above IQAir's daily PM2.5 (bars), 1 to 28 Nov.
F = S["fires_250km"]; P = S["daily_pm25"]; days = [k for k in sorted(F) if k <= "2026-11-28"]
FV = EV["fires"]; LD = EV["lahore_days"]
W, l, r = 720, 46, 16; top1, h1 = 78, 120; top2, h2 = 250, 120; Hh = top2 + h2 + 62
o = head(W, Hh, "Two bar charts for 1 to 28 November 2026. Fire spots within 250 km of Lahore fall from {hi} on 8 November to {a} on 27 November and {b} on 28 November. IQAir’s daily PM2.5 figure for Lahore is lowest on 13 November at {lo} and reaches {p} on 28 November",
         "Fire spots near Lahore fell to {a}; the daily air figure rose to {p}",
         "Each day from 1 to 28 Nov 2026",
         hi=f"{FV['highest']:,}", a=FV["d27"], b=FV["d28"], lo=LD["d13"], p=LD["d28"])
bw = (W - l - r) / len(days)
o.append(f'<text x="16" y="{top1-12}" font-size="11" font-weight="700" fill="{INK}">{T("Fire spots within 250 km of Lahore, all satellites")}</text>')
y1 = lambda v: top1 + h1 - v / 3000 * h1
for g in (1000, 2000, 3000):
    o.append(f'<line x1="{l}" x2="{W-r}" y1="{y1(g):.1f}" y2="{y1(g):.1f}" stroke="{HAIR}"/><text x="{l-6}" y="{y1(g)+3:.1f}" font-size="9.5" text-anchor="end" fill="{INK3}">{g:,}</text>')
o.append(f'<text x="16" y="{top2-12}" font-size="11" font-weight="700" fill="{INK}">{T("Lahore’s daily PM2.5 on IQAir, µg/m³ (IQAir’s day runs from 5 am to 5 am)")}</text>')
y2 = lambda v: top2 + h2 - v / 300 * h2
for g in (100, 200, 300):
    o.append(f'<line x1="{l}" x2="{W-r}" y1="{y2(g):.1f}" y2="{y2(g):.1f}" stroke="{HAIR}"/><text x="{l-6}" y="{y2(g)+3:.1f}" font-size="9.5" text-anchor="end" fill="{INK3}">{g}</text>')
for i, k in enumerate(days):
    x = l + i * bw + 2; last = k >= "2026-11-27"
    f = F[k]; p = P[k]
    o.append(f'<rect x="{x:.1f}" y="{y1(f):.1f}" width="{bw-4:.1f}" height="{top1+h1-y1(f):.1f}" fill="{PKC}" opacity="{1 if last else 0.55}"/>')
    o.append(f'<text x="{x+bw/2-2:.1f}" y="{y1(f)-4:.1f}" font-size="8" text-anchor="middle" font-weight="{700 if last else 400}" fill="{INK}">{f:,}</text>')
    o.append(f'<rect x="{x:.1f}" y="{y2(p):.1f}" width="{bw-4:.1f}" height="{top2+h2-y2(p):.1f}" fill="{FIRE}" opacity="{1 if last else 0.55}"/>')
    o.append(f'<text x="{x+bw/2-2:.1f}" y="{y2(p)-4:.1f}" font-size="8" text-anchor="middle" font-weight="{700 if last else 400}" fill="{INK}">{int(p + 0.5)}</text>')
    o.append(f'<text x="{x+bw/2-2:.1f}" y="{top2+h2+13}" font-size="9.5" text-anchor="middle" fill="{INK3}">{int(k[8:])}</text>')
o.append(f'<line x1="{l}" x2="{W-r}" y1="{top1+h1}" y2="{top1+h1}" stroke="{INK3}"/><line x1="{l}" x2="{W-r}" y1="{top2+h2}" y2="{top2+h2}" stroke="{INK3}"/>')
o.append(f'<text x="{W/2:.0f}" y="{top2+h2+27}" font-size="9.5" text-anchor="middle" fill="{INK3}">{T("November 2026")}</text>')
o.append(f'<text x="16" y="{Hh-20}" font-size="9" fill="{INK3}">{T("Fires: NASA FIRMS, near real time, via HamariHawa’s daily archive, retrieved 29 Nov. Fog and cloud hide fires from satellites.")}</text>')
o.append(f'<text x="16" y="{Hh-8}" font-size="9" fill="{INK3}">{T("Air: IQAir’s daily city figure for Lahore, read 29 Nov. HamariHawa")}</text>')
o.append("</svg>"); save("fires-air", o)

# 3. The day by the clock: two rows of hourly cells, 5 pm to 5 pm.
CK = EV["clock"]
def shade(v):  # pale to dark red between 100 and 330
    f = max(0.0, min(1.0, (v - 100) / 230)); a, b = (0xf7, 0xdd, 0xd8), (0x7d, 0x0c, 0x08)
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3)), f
W, l, r = 720, 112, 16; cw = (W - l - r) / 25; top = 96; ch = 44; gap = 10; Hh = top + 2 * ch + gap + 74
o = head(W, Hh, "Lahore’s hourly PM2.5 figure laid out by the clock for two days, from 5 pm to 5 pm. Both rows are palest in mid-afternoon, darken from late afternoon, are darkest from late night to 8 am and fade again by early afternoon; the second night is darker than the first",
         "Lahore by the clock: worst from late night to 8 am, best at 2 to 3 pm",
         "IQAir city figure for Lahore, PM2.5 in µg/m³, each hour from 5 pm to 5 pm, Pakistan time. Darker means more polluted")
rows = [(T("Fri 27 → Sat 28 Nov"), D.datetime(2026, 11, 27, 17)), (T("Sat 28 → Sun 29 Nov"), D.datetime(2026, 11, 28, 17))]
for ri, (lab, t0) in enumerate(rows):
    yy = top + ri * (ch + gap)
    o.append(f'<text x="12" y="{yy+ch/2+4:.1f}" font-size="9" font-weight="700" fill="{INK}">{lab}</text>')
    for i in range(25):
        t = t0 + D.timedelta(hours=i); v = L[t]; col, f = shade(v); x = l + i * cw
        o.append(f'<rect x="{x+0.6:.1f}" y="{yy}" width="{cw-1.2:.1f}" height="{ch}" fill="{col}" rx="2"/>')
        o.append(f'<text x="{x+cw/2:.1f}" y="{yy+ch/2+3.5:.1f}" font-size="9.5" font-weight="700" text-anchor="middle" fill="{"#fff" if f > 0.45 else INK}">{int(v + 0.5)}</text>')
yb = top + 2 * ch + gap
for i, lab in [(0, "5 pm"), (3, "8 pm"), (7, "midnight"), (10, "3 am"), (13, "6 am"), (15, "8 am"), (19, "noon"), (22, "3 pm")]:
    x = l + i * cw + cw / 2
    o.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{yb+2}" y2="{yb+6}" stroke="{INK3}"/><text x="{x:.1f}" y="{yb+18}" font-size="9.5" text-anchor="middle" fill="{INK3}">{T(lab)}</text>')
def brace(i0, i1, text, anchor="middle"):
    x0, x1 = l + i0 * cw + 1, l + (i1 + 1) * cw - 1; xm = (x0 + x1) / 2
    o.append(f'<path d="M{x0:.1f} {top-6} V{top-11} H{x1:.1f} V{top-6}" fill="none" stroke="{INK}" stroke-width="1"/>')
    o.append(f'<text x="{x0 if anchor == "start" else x1 if anchor == "end" else xm:.1f}" y="{top-16}" font-size="10" text-anchor="{anchor}" fill="{INK}">{T(text)}</text>')
brace(0, 1, "sunset", "start")
brace(6, 9, "the city asleep")
brace(14, 15, "school hours")
brace(21, 22, "best air of the day", "end")
o.append(f'<text x="16" y="{Hh-20}" font-size="9" fill="{INK3}">{T("Both mornings were at a weekend; “school hours” marks 7 to 9 am, when children leave home on a school day.")}</text>')
o.append(f'<text x="16" y="{Hh-8}" font-size="9" fill="{INK3}">{T("IQAir hourly city figure (median of stations), read on 29 Nov. The WHO guideline for a day is 15 µg/m³. HamariHawa")}</text>')
o.append("</svg>"); save("clock", o)

# 4. The lid: the same city at 3 pm and at midnight (a drawing; heights from the GFS model, not to scale).
LID = EV["lid"]
W, Hh = 720, 330; pw = 330; gy = 262
o = head(W, Hh, "Drawing of Lahore under a lid of air. At 3 pm the lid is about 1,000 metres up and the day’s pollution is spread through a deep layer. At midnight the lid is under 100 metres, just above the rooftops, and the pollution is packed beneath it",
         "The same city, the same pollution, a lower lid",
         "A drawing, not to scale. Lid height from the GFS weather model; nobody measures it over Lahore")
seed = [12345]
def rnd01():
    seed[0] = (seed[0] * 1103515245 + 12345) % 2147483648; return seed[0] / 2147483648
def panel(x0, title, lid_y, lid_label, n, value_label, sky, night):
    o.append(f'<rect x="{x0}" y="62" width="{pw}" height="{gy-62}" fill="{sky}" rx="4"/>')
    o.append(f'<text x="{x0+10}" y="80" font-size="12" font-weight="700" fill="{"#fff" if night else INK}">{T(title)}</text>')
    if night: o.append(f'<circle cx="{x0+pw-28}" cy="84" r="9" fill="#f4f1de"/><circle cx="{x0+pw-24}" cy="81" r="8" fill="{sky}"/>')
    else: o.append(f'<circle cx="{x0+pw-28}" cy="84" r="10" fill="#f2b632"/>')
    for i in range(n):  # pollution: the same city, spread through whatever depth the lid allows
        px = x0 + 8 + rnd01() * (pw - 16); py = lid_y + 5 + rnd01() * (gy - lid_y - 8)
        o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.1" fill="{"#f0c9a8" if night else "#8a5a3c"}" opacity="{0.85 if night else 0.6}"/>')
    bx = x0 + 6
    for wdt, hgt in [(22, 16), (14, 26), (26, 12), (18, 20), (30, 14), (12, 30), (24, 18), (20, 12), (16, 24), (28, 15), (18, 21), (22, 13), (14, 27), (26, 17)]:
        if bx + wdt > x0 + pw - 6: break
        o.append(f'<rect x="{bx}" y="{gy-hgt}" width="{wdt}" height="{hgt}" fill="{"#2a2a33" if night else "#55555e"}"/>'); bx += wdt + 3
    o.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{lid_y}" y2="{lid_y}" stroke="{"#fff" if night else INK}" stroke-width="2" stroke-dasharray="7 4"/>')
    o.append(f'<text x="{x0+10}" y="{lid_y-6}" font-size="10.5" font-weight="700" fill="{"#fff" if night else INK}">{T(lid_label)}</text>')
    o.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{gy}" y2="{gy}" stroke="{INK}" stroke-width="2"/>')
    o.append(f'<text x="{x0+pw/2:.0f}" y="{gy+18}" font-size="11" font-weight="700" text-anchor="middle" fill="{FIRE}">{value_label}</text>')
panel(16, "About 3 pm", 110, "the lid: about 1,000 m up", 150, T("PM2.5 at its lowest: {a} to {b} µg/m³", a=CK["low_sun"], b=CK["low_sat"]), "#dbe9f6", False)
panel(16 + pw + 28, "Midnight", gy - 44, "the lid: under 100 m", 210, T("PM2.5 around {a} µg/m³", a=300), "#1f2a44", True)
assert 950 <= LID["afternoon_peak_28"] <= 1050 and LID["night_max_m"] < 100 and CK["night2_2300_to_0800_min"] >= 290
o.append(f'<text x="16" y="{Hh-20}" font-size="9" fill="{INK3}">{T("After sunset the ground cools and the air near it stops rising, so what the city emits stays in a shallow layer. The next day’s sun lifts the lid again.")}</text>')
o.append(f'<text x="16" y="{Hh-8}" font-size="9" fill="{INK3}">{T("Lid: NOAA GFS mixing-layer height over Lahore, 27 to 29 Nov 2026, via Open-Meteo. PM2.5: IQAir city figure. HamariHawa")}</text>')
o.append("</svg>"); save("lid", o)
print("ok", LANG)
