#!/usr/bin/env python3
"""Build the published report from analysis/data/report.json.

Fills article.<lang>.tmpl.html (the charts, icon rows and tables come from the evidence, the words from
strings.<lang>.json) into article.<lang>.html, writes meta.json, and puts the evidence file, the tables, the
script and the stylesheet into site/public/report/lahore-shutdowns-generators/.

Usage: python3.12 -I scripts/reports/lahore-shutdowns-generators/build_public.py
Then, from the repository root: python3.12 -I scripts/build-reports.py and python3.12 -I scripts/build-pages.py
"""
import csv, json, re, shutil
from datetime import date
from pathlib import Path

SLUG, PUBLISHED = "lahore-shutdowns-generators", "2026-12-19"
root = Path(__file__).resolve().parent
data = root / "analysis/data"
out = root.parents[2] / "site/public/report" / SLUG
out.mkdir(parents=True, exist_ok=True)
LANGS = ("en", "ur", "hi")
STR = {L: json.loads((root / f"strings.{L}.json").read_text(encoding="utf-8")) for L in LANGS}
for L in LANGS:
    assert set(STR[L]) == set(STR["en"]), (L, set(STR[L]) ^ set(STR["en"]))
    for k, v in STR["en"].items():
        assert sorted(re.findall(r"\{\w+\}", v)) == sorted(re.findall(r"\{\w+\}", STR[L][k])), (L, k)
    assert len(STR[L]["hourly_ticks"].split("|")) == 7, L

# The evidence file, published as prepared on 16 December; only its status changes.
doc = json.loads((data / "report.json").read_text(encoding="utf-8"))
assert doc["status"] == "unpublished English draft"
doc["status"] = "published 19 December 2026 in English, Urdu and Hindi; evidence as prepared on 16 December 2026"
doc["inputs"] = [i for i in doc["inputs"] if not i.endswith(".pdf")]
(out / "data.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
e = {v["id"]: v["value"] for v in doc["evidence"]}
for name in ("gulberg-iii-2047.json", "gulberg-iii-20261216.json", "gfs-20261216.json", "lesco-rows.csv"):
    shutil.copy(data / name, out / name)
# One schedule file in the manifest (20 September) is outside the sample.
(out / "lesco-files.sha256").write_text("".join(
    line for line in (data / "lesco-files.sha256").read_text().splitlines(True) if "20-09-2026" not in line))
for filename, records in [("paired-days", e["paired_days"]["points"]), ("scenarios", [
        dict(group=k, **v) for k in ("one_hour", "accumulation", "one_business", "fuel_precision", "duration", "alternatives", "restored")
        for v in e[k]])]:
    with (out / (filename + ".csv")).open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

engine = """<g stroke="#292827" stroke-width="1.6" stroke-linejoin="round">
<path d="M7 6V2H3M3 21H34" fill="none" stroke-width="2.8"/>
<rect x="2" y="5" width="32" height="15" rx="1" fill="#ffc14b"/>
<path d="M5 9h9m-9 3h9m-9 3h9M17 6v13m9-13v13M29 9h3m-3 3h3"/>
<path d="M23 7l-5 6h4l-2 5 5-7h-4z" fill="#292827" stroke="none"/></g>"""
drum = """<g stroke="#292827" stroke-width="1.15" stroke-linejoin="round">
<path fill="#e55c39" d="M2 3Q10 -1 18 3V23Q10 27 2 23Z"/>
<ellipse cx="10" cy="3" rx="8" ry="2" fill="#ffd7a6"/>
<path d="M1 9q9 3 18 0M1 17q9 3 18 0" stroke-width="1.7" fill="none"/>
<path d="M5 6v16" stroke="#fff" opacity=".5"/></g>"""
mini = '<path d="M1 1h8v12H1z" fill="currentColor"/><path d="M0 5h10M0 9h10" stroke="white" stroke-width=".9"/>'


def article(L):
    S = STR[L]
    body = (root / f"article.{L}.tmpl.html").read_text(encoding="utf-8")
    assert "rivate draft" not in body and "Gulberg-" not in body

    def put(key, content):
        nonlocal body
        marker = "<!-- " + key + " -->"
        assert body.count(marker) == 1, (L, key)
        body = body.replace(marker, content)

    def svg(w, h, alt, inside):
        return f'<svg role="img" aria-label="{alt}" viewBox="0 0 {w} {h}" class="rchart">{inside}</svg>'

    def icons(name, w, h, columns, rows, shape, alt):
        items = "".join(f'<use href="#{name}" x="{x*w}" y="{y*h}"/>' for y in range(rows) for x in range(columns))
        return svg(w * columns, h * rows, alt, f'<defs><g id="{name}">{shape}</g></defs>' + items)

    put("engines", icons("set", 39, 26, 10, 5, engine, S["alt_engines"]))
    put("drums", icons("barrel", 23, 30, 5, 2, drum, S["alt_drums"]))
    put("winter", "".join(f'<div class="month"><b>{S["month"].format(i=i)}</b><span dir="ltr">{S["month_add"]}</span>' +
        icons(f"tank{i}", 11, 15, 30, 10, mini, S["alt_month"]) +
        f'<strong>{S["so_far"].format(n=f"{60000*i:,}")}</strong></div>' for i in (1, 2, 3)))

    def row(name, v, show_cost=False):
        cost = f'<td>{v["diesel_cost_pkr"]:,.0f}</td>' if show_cost else ""
        mass = v["PM10_kg"]
        pm = S["grams"].format(n=f"{mass*1000:.0f}") if mass < 1 else S["kg"].format(n=f"{mass:,.1f}")
        return (f'<tr><td>{name}</td><td>{S["litres_short"].format(n=format(v["diesel_litres"], ",.0f"))}</td>{cost}'
                f'<td>{pm}</td><td>{S["kg"].format(n=format(v["NOx_kg"], ",.1f"))}</td></tr>')

    put("totals", "".join(row(S["day" if v["active_days"] == 1 else "days"].format(n=v["active_days"]), v, True) for v in e["accumulation"]))
    put("sizes", "".join(row(v["sets"], v) for v in e["one_hour"]))

    def bar(label, pct, info, inner=100):
        return f'<div class="strip"><b>{label}</b><div class="track"><i style="width:{pct}%"><em style="width:{inner}%"></em></i></div><span>{info}</span></div>'

    ranges = ""
    for m in (5, 12, 15, 60):
        lo, _, hi = [v["diesel_litres"] for v in e["duration"] if v["minutes_per_start"] == m]
        ranges += bar(S["min"].format(m=m), 100 * hi / 1080000, S["range_info"].format(lo=f"{lo:,.0f}", hi=f"{hi:,.0f}"), 100 * lo / hi)
    put("ranges", ranges)
    put("divisions", "".join(bar(S["div_" + k], v["pct"], S["div_info"].format(r=v["repeated"], l=v["listed"], p=v["pct"]))
                              for k, v in e["lesco_divisions"].items()))
    put("savings", "".join(bar(S["min_day"].format(m=v["minutes_per_start"]), 100 * v["minutes_per_start"] / 60,
        S["saved_info"].format(pm=f"{v['PM10_kg']:.0f}", d=f"{v['diesel_litres']/200:.0f}")) for v in e["restored"]))
    day = lambda iso: S["date"].format(d=int(iso[8:]), mon=S["mon_" + iso[5:7]])
    dates = {}
    for r in e["lesco_named_feeders"]:
        dates.setdefault(r["date"], {})[r["code"]] = f'<a href="{r["source"]}">{S["window"].format(end=S["end_" + r["end"]])}</a>'
    put("windows", "".join("<tr><td>" + day(d) + "</td>" +
        "".join("<td>" + cells.get(code, "—") + "</td>" for code in ("17513", "17522")) + "</tr>" for d, cells in dates.items()))

    def label(x, y, t, c="#494847", anchor="middle"):
        return f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{anchor}" font-size="14">{t}</text>'

    def dot(x, y, c, t):
        return f'<circle cx="{x}" cy="{y}" r="4.7" fill="{c}" stroke="white"><title>{t}</title></circle>'

    def grid(y, n):
        return f'<path stroke="#ddd" d="M42 {y}h477"/>' + label(34, y + 5, n, anchor="end")

    series = e["hourly"]["hours"][:7]
    chart = '<rect x="196" width="154" height="182" fill="#ffedcf"/>' + label(273, 17, S["hourly_band"])
    for n in [150, 200, 250, 300]:
        chart += grid(280 - .72 * n, n)
    for i, tick in enumerate(S["hourly_ticks"].split("|")):
        chart += label(42 + 77 * i, 203, tick)
    for key, color, name, xpos in [("kickstart-mm-alam", "#bc2d20", S["kickstart"], 45), ("lahore", "#21658b", S["lahore"], 295)]:
        xy = [(42 + 77 * i, 280 - .72 * v[key]) for i, v in enumerate(series)]
        chart += f'<polyline points="{" ".join(f"{x},{y}" for x, y in xy)}" fill="none" stroke="{color}" stroke-width="3"/>'
        chart += "".join(dot(x, y, color, v[key]) for (x, y), v in zip(xy, series))
        chart += dot(xpos, 228, color, name) + label(xpos + 10, 233, name, color, "start")
    put("hourly", svg(540, 244, S["alt_hourly"], chart))
    chart = label(43, 16, S["scatter_y"], anchor="start")
    for n in (120, 160, 200, 240, 280):
        chart += grid(314 - n, n)
    for n in range(0, 41, 5):
        chart += label(42 + n * 11.9, 214, n)
    for pt in e["paired_days"]["points"]:
        n, v = pt["listed"], pt["pm25_ug_m3"]
        chart += dot(42 + n * 11.9, 314 - v, "#c83222", S["scatter_tip"].format(date=day(pt["date"]), n=n, v=v))
    chart += label(67, 35, day("2026-11-02"), anchor="start") + label(478, 100, day("2026-11-22")) + label(280, 238, S["scatter_x"])
    put("scatter", svg(540, 246, S["alt_scatter"], chart))
    assert "<!--" not in body, L
    # The three languages share one page, so ids and the links to them carry the language.
    if L != "en":
        body = re.sub(r'\bid="([^"]+)"', rf'id="\1-{L}"', body)
        body = re.sub(r'href="#([^"]+)"', rf'href="#\1-{L}"', body)
    (root / f"article.{L}.html").write_text(body, encoding="utf-8")


for L in LANGS:
    article(L)

js = (root / "report.js").read_text(encoding="utf-8")
assert js.count("/*DATA*/ null") == 1
payload = {"factors": e["factors"]["kg_per_100_litres"], "box": dict(e["circle"], index=e["aqi_model"]),
           "str": {L: {k: v for k, v in STR[L].items() if k.startswith("js_")} for L in LANGS}}
(out / "report.js").write_text(js.replace("/*DATA*/ null", json.dumps(payload, ensure_ascii=False)), encoding="utf-8")
shutil.copy(root / "report.css", out / "report.css")

en = STR["en"]
meta = {"title": en["meta_title"], "slug": SLUG, "path": f"/report/{SLUG}/", "description": en["meta_description"],
        "date_published": PUBLISHED, "abstract": en["meta_abstract"], "inLanguage": list(LANGS),
        "translations": {L: {"title": STR[L]["meta_title"], "description": STR[L]["meta_description"],
                             "abstract": STR[L]["meta_abstract"]} for L in ("ur", "hi")},
        "scripts": ["report.js"], "styles": ["report.css"], "og_image": f"/report/{SLUG}/share.jpg"}
(root / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("built", SLUG, "into", out)
