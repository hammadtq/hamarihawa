#!/usr/bin/env python3
"""Build the "Use the data" page, the "Fire trends" page and the rolling "Updates" page (plus its Atom feed).

To post an update: add an entry at the top of site/public/updates/updates.json
(id, date, title and body in en/ur/hi; body is HTML), then run this script and deploy.
The data and trends page text lives in scripts/pages/{data,trends}-{en,ur,hi}.html; the trends
charts are drawn by site/public/trends/trends.js into the [data-chart] placeholders.

Usage: python3 -I scripts/build-pages.py
Writes site/public/data/index.html, site/public/trends/index.html, site/public/updates/index.html,
site/public/updates/feed.xml.
"""
import html, json, math, os, re
from datetime import date

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PUB = os.path.join(ROOT, "site", "public")
SITE = "https://hamarihawa.org"
CSS_V = re.search(r"app\.css\?v=(\d+)", open(os.path.join(PUB, "index.html")).read()).group(1)
LANGS = ("en", "ur", "hi")
with open(os.path.join(ROOT, "site/src/films.json"), encoding="utf-8") as films_file:
    FILMS = json.load(films_file)

MONTHS = {
    "en": "January February March April May June July August September October November December".split(),
    "ur": "جنوری فروری مارچ اپریل مئی جون جولائی اگست ستمبر اکتوبر نومبر دسمبر".split(),
    "hi": "जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर".split(),
}
NAV = [("/", "map", "Live map", "تازہ نقشہ", "लाइव नक्शा"), ("/air/", "air", "City air", "شہروں کی ہوا", "शहरों की हवा"),
       ("/rankings/", "rankings", "Rankings", "درجہ بندی", "रैंकिंग"), ("/sites/", "sites", "Pollution sites", "آلودگی کے مقامات", "प्रदूषण के ठिकाने"),
       ("/trends/", "trends", "Fire trends", "آگ کا رجحان", "आग का रुझान"), ("/reports/", "reports", "Reports", "رپورٹس", "रिपोर्ट"),
       ("/about/", "about", "About", "تعارف", "परिचय")]
# The site footer, one for every page. Generated pages get it from page() (and the Worker's pages from
# shell.html); hand-written pages (map, about, pollution sites) carry it between FOOT_START and FOOT_END,
# which stamp_footers() rewrites. Text swaps language through data-en/ur/hi, like the nav.
FOOT_START, FOOT_END = "<!-- site-footer:start -->", "<!-- site-footer:end -->"
SOCIAL = [("https://x.com/hamarihawa", "X"), ("https://www.youtube.com/@hamarihawa", "YouTube"),
          ("https://www.facebook.com/hamarihawa", "Facebook"), ("https://www.linkedin.com/company/hamarihawa/", "LinkedIn")]
FOOT_COLS = [
    (("Explore", "دیکھیں", "देखें"), [(h, en, ur, hi) for h, _, en, ur, hi in NAV if h != "/about/"]
     + [("/fires/", "Daily fires", "روزانہ آگ", "रोज़ की आग")]),
    (("Data and method", "ڈیٹا اور طریقۂ کار", "डेटा और तरीका"), [
        ("/data/", "Use the data", "ڈیٹا استعمال کریں", "डेटा इस्तेमाल करें"),
        ("/updates/", "What's new", "نیا کیا ہے", "नया क्या है"),
        ("/about/", "About and method", "تعارف اور طریقۂ کار", "परिचय और तरीका"),
        ("https://github.com/hammadtq/hamarihawa", "Source code on GitHub", "سورس کوڈ GitHub پر", "सोर्स कोड GitHub पर")]),
    (("Follow", "ہمیں فالو کریں", "हमें फ़ॉलो करें"), [(h, n, n, n) for h, n in SOCIAL]),
]
TAGLINE = ("Live fire and air map of Pakistan and North India, from NASA satellite data.",
           "پاکستان اور شمالی ہندوستان میں آگ اور ہوا کا تازہ نقشہ، ناسا کے سیٹلائٹ ڈیٹا سے۔",
           "पाकिस्तान और उत्तर भारत में आग और हवा का लाइव नक्शा, नासा के उपग्रह डेटा से।")
MAKER = ("Made by Hammad Tariq", "بنانے والے: حماد طارق", "बनाने वाले: हम्माद तारिक़")


def _i18n(en, ur, hi):
    e = html.escape
    return f'data-en="{e(en)}" data-ur="{e(ur)}" data-hi="{e(hi)}">{e(en)}'


def site_footer():
    cols = []
    for (h_en, h_ur, h_hi), links in FOOT_COLS:
        items = "".join(
            f'<li><a href="{h}"{" rel=\"me\"" if (h, en) in SOCIAL else ""} {_i18n(en, ur, hi)}</a></li>'
            for h, en, ur, hi in links)
        cols.append(f'    <nav class="sf-col" aria-label="{html.escape(h_en)}"><p class="sf-h" {_i18n(h_en, h_ur, h_hi)}</p>'
                    f"<ul>{items}</ul></nav>")
    return (f'{FOOT_START}\n<footer class="site-foot" id="site-footer">\n  <div class="sf-wrap">\n'
            f'    <div class="sf-brand"><p class="sf-name">HamariHawa</p><p {_i18n(*TAGLINE)}</p>'
            f'<p><a href="https://hammadtariq.com/" rel="author" {_i18n(*MAKER)}</a></p></div>\n'
            + "\n".join(cols) + f"\n  </div>\n</footer>\n{FOOT_END}")


def stamp_footers():
    """Put the current footer into the hand-written pages, between the markers."""
    for rel in ("index.html", "about/index.html", "sites/index.html"):
        path = os.path.join(PUB, rel)
        text = open(path, encoding="utf-8").read()
        i, j = text.index(FOOT_START), text.index(FOOT_END) + len(FOOT_END)
        open(path, "w", encoding="utf-8").write(text[:i] + site_footer() + text[j:])
    print("footers stamped")


def fmt_date(iso, lang):
    d = date.fromisoformat(iso)
    return f"{d.day} {MONTHS[lang][d.month - 1]} {d.year}"


def page(path, title, desc, articles, jsonld, extra_head="", scripts="", wide=False,
         og_image="/og/map-v3.png", og_alt="HamariHawa: live fire and air map of Pakistan and India", current=None):
    url = f"{SITE}{path}"
    t, dsc = html.escape(title), html.escape(desc)
    on = lambda h, k: k == current if current else h == path or (k == "reports" and path.startswith("/report"))
    nav = "\n".join(f'    <a href="{h}" data-nav="{k}"{' aria-current="page"' if on(h, k) else ""} data-en="{en}" data-ur="{ur}" data-hi="{hi}">{en}</a>'
                     for h, k, en, ur, hi in NAV)
    arts = "\n".join(f'<article data-lang="{l}"{"" if l == "en" else " hidden"}>\n{articles[l]}\n</article>'
                     for l in LANGS)
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
<!-- Google tag (gtag.js), only on the real site so local and preview traffic isn't counted -->
<script>
  if (location.hostname === "hamarihawa.org") {{
    var s = document.createElement("script");
    s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=G-JQFHSTFN9H";
    document.head.appendChild(s);
  }}
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-JQFHSTFN9H');
</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t} · HamariHawa</title>
<meta name="description" content="{dsc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{t} · HamariHawa">
<meta property="og:description" content="{dsc}">
<meta property="og:site_name" content="HamariHawa">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{html.escape(og_alt)}">
<meta property="og:locale" content="en_GB">
<meta property="og:locale:alternate" content="ur_PK">
<meta property="og:locale:alternate" content="hi_IN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@hamarihawa">
<meta name="twitter:creator" content="@hammadtariq">
<meta name="twitter:title" content="{t} · HamariHawa">
<meta name="twitter:description" content="{dsc}">
<meta name="twitter:image" content="{SITE}{og_image}">
<meta name="twitter:image:alt" content="{html.escape(og_alt)}">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/atom+xml" title="HamariHawa updates" href="/updates/feed.xml">
{extra_head}<script type="application/ld+json">
{jsonld if isinstance(jsonld, str) else json.dumps(jsonld, ensure_ascii=False, indent=1)}
</script>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath d='M16 3c2 6 9 9 9 17a9 9 0 0 1-18 0c0-5 3-7 4-11 1 3 2 4 3 4 0-4 0-7 2-10z' fill='none' stroke='%23d62d20' stroke-width='2.4' stroke-linejoin='round'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Kalam:wght@400;700&family=Inter:wght@400;500;600&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap">
<link rel="stylesheet" href="/app.css?v={CSS_V}">
<style>
  .doc {{ max-width: 760px; margin: 0 auto; padding: 36px 20px 60px; }}
  .doc h1 {{ font-family: var(--hand); font-size: clamp(32px, 5vw, 44px); }}
  .doc h2 {{ font-size: 23px; margin: 34px 0 8px; }}
  .doc h3 {{ font-size: 18px; margin: 20px 0 6px; }}
  .doc p, .doc li {{ color: var(--ink-2); font-size: 16.5px; line-height: 1.65; }}
  .doc p + p {{ margin-top: 10px; }}
  .doc ul, .doc ol {{ padding-inline-start: 22px; margin: 8px 0; }}
  .doc li + li {{ margin-top: 6px; }}
  .doc code {{ font-size: 14px; background: #f4f2ec; padding: 1px 5px; border-radius: 4px; overflow-wrap: anywhere; }}
  .doc.wide {{ max-width: 980px; }}
  .doc .byline {{ color: var(--ink-3); font-size: 14px; margin-top: 4px; }}
  .doc .lede {{ font-size: 18px; color: var(--ink); margin-top: 8px; }}
  .doc .callout {{ padding: 16px 20px; margin: 22px 0; }}
  .doc .callout p {{ color: var(--ink); }}
  .doc .entry {{ padding: 18px 0; border-top: 1px dashed var(--hair); }}
  .doc .entry time {{ font-family: var(--hand); color: var(--ink-3); font-size: 15px; }}
  .doc .entry h2 {{ margin: 2px 0 6px; font-size: 21px; }}
  .doc .entry h2 a {{ color: inherit; text-decoration: none; }}
  .doc table {{ border-collapse: collapse; width: 100%; font-size: 14.5px; margin: 10px 0; }}
  .doc th, .doc td {{ text-align: start; padding: 6px 8px; border-bottom: 1px solid var(--hair); vertical-align: top; color: var(--ink-2); }}
  .doc .table-wrap {{ overflow-x: auto; }}
  article[hidden] {{ display: none; }}
  html[lang="ur"] .doc p, html[lang="ur"] .doc li, html[lang="ur"] .doc td {{ line-height: 2.2; font-size: 15.5px; }}
  html[lang="ur"] .doc h1, html[lang="ur"] .doc h2, html[lang="ur"] .doc h3 {{ font-family: var(--urdu); line-height: 1.9; }}
  @media (max-width: 860px) {{ .doc {{ padding: 24px 16px 48px; }} }}
</style>
</head>
<body>
<header class="top">
  <a class="brand" href="/" aria-label="HamariHawa home">
    <span class="mark" aria-hidden="true"><svg viewBox="0 0 32 32" width="30" height="30"><path d="M16 3c2 6 9 9 9 17a9 9 0 0 1-18 0c0-5 3-7 4-11 1 3 2 4 3 4 0-4 0-7 2-10z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M5 24c4-2 7 2 11 0s7-2 11 0" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></span>
    <span class="word">HamariHawa</span>
  </a>
  <nav class="menu" aria-label="Pages">
{nav}
  </nav>
  <div class="top-right">
    <a class="gh" href="https://github.com/hammadtq/hamarihawa" aria-label="Source code on GitHub" title="Source code on GitHub"><svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8z"/></svg></a>
    <div class="lang" role="group" aria-label="Language">
      <button data-lang="en">EN</button><button data-lang="ur" lang="ur">اردو</button><button data-lang="hi" lang="hi">हिन्दी</button>
    </div>
  </div>
</header>

<main class="doc{" wide" if wide else ""}">
{arts}
</main>
{site_footer()}

<script src="https://cdn.jsdelivr.net/npm/roughjs@4.6.6/bundled/rough.js"></script>
<script>
(() => {{
  let lang = "en";
  try {{ lang = localStorage.getItem("hh-lang") || "en"; }} catch {{}}
  const qLang = new URLSearchParams(location.search).get("lang");
  if (qLang) lang = qLang;
  if (!["en", "ur", "hi"].includes(lang)) lang = "en";
  function apply() {{
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ur" ? "rtl" : "ltr";
    document.querySelectorAll("article[data-lang]").forEach((a) => {{ a.hidden = a.dataset.lang !== lang; }});
    document.querySelectorAll(".lang button").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
    document.querySelectorAll("[data-en]").forEach((el) => {{ el.textContent = el.dataset[lang] || el.dataset.en; }});
    sketch();
    dispatchEvent(new CustomEvent("hh:lang", {{ detail: lang }}));
  }}
  function sketch() {{
    if (!window.rough) return;
    document.querySelectorAll("article:not([hidden]) .sketch").forEach((el) => {{
      const w = el.clientWidth, h = el.clientHeight;
      el.querySelector("svg.rough")?.remove();
      const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
      svg.setAttribute("class", "rough"); svg.setAttribute("viewBox", `0 0 ${{w}} ${{h}}`);
      svg.appendChild(rough.svg(svg).rectangle(1.5, 1.5, w - 3, h - 3, {{ roughness: 1, bowing: 0.8, stroke: "#2b2b2b", strokeWidth: 1.1, seed: 5 }}));
      el.appendChild(svg);
    }});
  }}
  document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => {{
    lang = b.dataset.lang;
    try {{ localStorage.setItem("hh-lang", lang); }} catch {{}}
    apply();
  }}));
  addEventListener("resize", sketch);
  if (!window.rough) document.documentElement.classList.add("no-rough");
  apply();
}})();
</script>
<script src="/city-search.js?v=2" defer></script>
{scripts}</body>
</html>
"""


# Written out in full: Google's Dataset check rejects a bare {"@id"} reference as the creator.
ORG = {"@type": "Organization", "@id": f"{SITE}/#org", "name": "HamariHawa", "url": f"{SITE}/"}


def updates():
    entries = json.load(open(os.path.join(PUB, "updates", "updates.json"), encoding="utf-8"))
    entries.sort(key=lambda e: e["date"], reverse=True)
    head = {
        "en": ("What's new", "Everything we add or fix on HamariHawa, newest first. Follow along with the <a href=\"/updates/feed.xml\">feed</a>."),
        "ur": ("نیا کیا ہے", "ہماری ہوا میں جو کچھ بھی شامل یا درست کیا جاتا ہے، وہ یہاں درج ہے، اور تازہ ترین سب سے اوپر ہے۔ <a href=\"/updates/feed.xml\">فیڈ</a> کے ذریعے باخبر رہیں۔"),
        "hi": ("नया क्या है", "हमारी हवा में जो कुछ भी जोड़ा या ठीक किया जाता है, वह यहाँ दर्ज है, सबसे नया सबसे ऊपर। ताज़ा जानकारी के लिए <a href=\"/updates/feed.xml\">फ़ीड</a> से जुड़ें।"),
    }
    arts = {}
    for l in LANGS:
        items = "\n".join(
            f'  <section class="entry" id="{e["id"]}"><time datetime="{e["date"]}">{fmt_date(e["date"], l)}</time>'
            f'<h2><a href="#{e["id"]}">{html.escape(e["title"][l])}</a></h2>{e["body"][l]}</section>' for e in entries)
        arts[l] = f'  <h1>{head[l][0]}</h1>\n  <p class="lede">{head[l][1]}</p>\n{items}'
    plain = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h)).strip()
    jsonld = {"@context": "https://schema.org", "@type": "Blog", "@id": f"{SITE}/updates/#blog", "name": "HamariHawa updates",
              "url": f"{SITE}/updates/", "inLanguage": ["en", "ur", "hi"], "publisher": ORG,
              "blogPost": [{"@type": "BlogPosting", "headline": e["title"]["en"], "datePublished": e["date"],
                            "url": f"{SITE}/updates/#{e['id']}", "description": plain(e["body"]["en"])[:300],
                            "author": ORG, "publisher": ORG, "image": f"{SITE}/og/map-v3.png"} for e in entries]}
    out = page("/updates/", "What's new", "Updates to HamariHawa, the live satellite fire and air map of Pakistan and India: new layers, data and fixes, newest first.",
               arts, jsonld)
    open(os.path.join(PUB, "updates", "index.html"), "w", encoding="utf-8").write(out)
    # Atom feed (English).
    feed = ['<?xml version="1.0" encoding="utf-8"?>', '<feed xmlns="http://www.w3.org/2005/Atom">',
            "<title>HamariHawa updates</title>", f'<link href="{SITE}/updates/"/>', f'<link rel="self" href="{SITE}/updates/feed.xml"/>',
            f"<id>{SITE}/updates/</id>", f"<updated>{entries[0]['date']}T00:00:00Z</updated>", "<author><name>HamariHawa</name></author>"]
    for e in entries:
        feed.append(f"<entry><title>{html.escape(e['title']['en'])}</title><link href=\"{SITE}/updates/#{e['id']}\"/>"
                    f"<id>{SITE}/updates/#{e['id']}</id><updated>{e['date']}T00:00:00Z</updated>"
                    f"<content type=\"html\">{html.escape(e['body']['en'].replace('href=\"/', f'href=\"{SITE}/'))}</content></entry>")
    feed.append("</feed>")
    open(os.path.join(PUB, "updates", "feed.xml"), "w", encoding="utf-8").write("\n".join(feed))
    print(f"updates: {len(entries)} entries")
    return entries[0]["date"]


def data_page():
    arts = {l: open(os.path.join(ROOT, "scripts", "pages", f"data-{l}.html"), encoding="utf-8").read().strip() for l in LANGS}
    jsonld = {"@context": "https://schema.org", "@type": "WebPage", "@id": f"{SITE}/data/#page", "name": "Use HamariHawa's data",
              "url": f"{SITE}/data/", "inLanguage": ["en", "ur", "hi"], "publisher": ORG, "isPartOf": {"@id": f"{SITE}/#website"},
              "about": ["Google Earth KML feed of fires and air pollution in Pakistan and India", "Open air-quality data APIs"]}
    out = page("/data/", "Use the data", "Open HamariHawa's live fires, city air, NO₂, haze and pollution sites in Google Earth, QGIS or ArcGIS, or use the JSON feeds.",
               arts, jsonld)
    open(os.path.join(PUB, "data", "index.html"), "w", encoding="utf-8").write(out)
    print("data page written")


def trends_page():
    arts = {l: open(os.path.join(ROOT, "scripts", "pages", f"trends-{l}.html"), encoding="utf-8").read().strip() for l in LANGS}
    js_v = int(os.path.getmtime(os.path.join(PUB, "trends", "trends.js")))
    jsonld = {"@context": "https://schema.org", "@type": "WebPage", "@id": f"{SITE}/trends/#page",
              "name": "Crop fire trends in Pakistan and India since 2019", "url": f"{SITE}/trends/",
              "inLanguage": ["en", "ur", "hi"], "publisher": ORG, "isPartOf": {"@id": f"{SITE}/#website"},
              "about": ["Crop residue burning in Punjab and Haryana", "Satellite fire counts by season, district, day and night"],
              "mainEntity": {"@type": "Dataset", "name": "HamariHawa daily fire archive",
                             "description": "Daily counts of satellite fire spots over Pakistan and India (and the northern plains, 25-35.5 N, 66-88.5 E, on their own) from NASA FIRMS, "
                                            "October-November 2019 onwards and every day since 1 October 2026, split by country, day/night pass and district.",
                             "url": f"{SITE}/trends/", "license": "https://creativecommons.org/licenses/by/4.0/",
                             "creator": ORG, "temporalCoverage": "2019-10-01/..",
                             "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/api/days"},
                                              {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{SITE}/api/districts"}]}}
    head = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">\n'
            f'<link rel="stylesheet" href="/trends/trends.css?v={js_v}">\n')
    scripts = ('<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>\n'
               f'<script src="/trends/trends.js?v={js_v}"></script>\n')
    out = page("/trends/", "Fire trends", "Crop burning in Pakistan and India since 2019: every October–November season compared, this year against last, "
               "district by district, from NASA satellite data.",
               arts, jsonld, extra_head=head, scripts=scripts, wide=True)
    open(os.path.join(PUB, "trends", "index.html"), "w", encoding="utf-8").write(out)
    print("trends page written")


REPORTS = [  # newest first: (path, date, title, summary per language)
    ("/report/lahore-shutdowns-generators/", "2026-12-19", "When Lahore loses power, what do generators emit?", {
        "en": "A model of what diesel generators could emit during power cuts in Gulberg, Lahore. If 50 uncontrolled 250 kVA generators each ran one hour a day, generic US EPA factors imply about 10 kg of exhaust particles a day and 915 kg over 90 days, from 180,000 litres of diesel. We counted no engines and measured no exhaust. LESCO's schedules, hourly air readings and what LESCO could publish to test it.",
        "ur": "لاہور کے علاقے گلبرگ میں بجلی کی بندش کے دوران ڈیزل جنریٹر کیا خارج کر سکتے ہیں، اس کا ایک ماڈل۔ اگر بغیر کنٹرول کے 250 kVA کے 50 جنریٹر روزانہ ایک ایک گھنٹہ چلیں تو US EPA کے عمومی عوامل کے مطابق 180,000 لیٹر ڈیزل سے روزانہ تقریباً 10 کلوگرام اور 90 دن میں 915 کلوگرام دھوئیں کے ذرات بنتے ہیں۔ ہم نے نہ انجن گنے اور نہ دھواں ناپا۔ ساتھ میں لیسکو کے شیڈول، ہوا کی گھنٹہ وار ریڈنگز، اور یہ کہ لیسکو اسے پرکھنے کے لیے کیا شائع کر سکتا ہے۔",
        "hi": "लाहौर के गुलबर्ग में बिजली कटौती के दौरान डीज़ल जनरेटर क्या छोड़ सकते हैं, इसका एक मॉडल। अगर बिना नियंत्रण वाले 250 kVA के 50 जनरेटर हर एक रोज़ एक घंटा चलें, तो US EPA के सामान्य फ़ैक्टरों से रोज़ क़रीब 10 kg और 90 दिन में 915 kg धुएँ के कण बनते हैं, 180,000 लीटर डीज़ल से। हमने न इंजन गिने, न धुआँ नापा। साथ में LESCO के शेड्यूल, हवा की घंटेवार रीडिंग और यह कि LESCO इसे परखने के लिए क्या छाप सकती है।"}),
    ("/report/lahore-still-air-nov-2026/", "2026-11-30", "A winter night in Lahore, hour by hour", {
        "en": "Two days in Lahore by the clock, with an hour-by-hour animation. The air was cleanest at 2 to 3 pm (168 and 132 µg/m³ of PM2.5), got worse from late afternoon, and stayed at or near its worst through the night and until 8 am (up to 322), on the days with the month's fewest fires nearby. A weather model puts the lid of air over the city at about 1,000 m in mid-afternoon and under 100 m at night.",
        "ur": "لاہور کے دو دن گھڑی کے حساب سے، گھنٹہ بہ گھنٹہ متحرک خاکے کے ساتھ۔ فضا دوپہر 2 سے 3 بجے سب سے صاف رہی (PM2.5 کے 168 اور 132 µg/m³)، سہ پہر ڈھلنے سے بگڑنے لگی، اور رات بھر اور صبح 8 بجے تک اپنی بدترین حالت پر یا اس کے قریب رہی (322 تک)؛ یہ وہ دن تھے جب آس پاس مہینے کی سب سے کم آگ تھی۔ ایک موسمی ماڈل کے مطابق شہر پر ہوا کا ڈھکن دوپہر کے بعد تقریباً 1,000 میٹر پر اور رات کو 100 میٹر سے نیچے ہوتا ہے۔",
        "hi": "लाहौर के दो दिन घड़ी के हिसाब से, घंटे-दर-घंटे ऐनिमेशन के साथ। हवा दोपहर 2 से 3 बजे सबसे साफ़ रही (PM2.5 के 168 और 132 µg/m³), दोपहर ढलने से बिगड़ने लगी, और रात भर और सुबह 8 बजे तक अपनी सबसे ख़राब हालत पर या उसके क़रीब रही (322 तक); ये वे दिन थे जब आसपास महीने की सबसे कम आग थी। एक मौसम मॉडल के मुताबिक़ शहर पर हवा का ढक्कन दोपहर बाद लगभग 1,000 मीटर पर और रात को 100 मीटर से नीचे होता है।"}),
    ("/report/ravi-drains/", "2026-11-24", "The Ravi darkens below Lahore: a nine-year satellite baseline of river colour for checking measures on sewage and industrial discharge", {
        "en": "On 47 of 49 low-cloud dates from 2018 to 2026 the Ravi was darker below Lahore than above it in satellite images, by 26% on a typical October date, with no clear trend. The fall begins about where a channel from the Mehmood Booti side enters the river. This is a baseline of colour, not of pollution, for checking measures on sewage and industrial discharge.",
        "ur": "2018 سے 2026 تک کم بادل والی 49 میں سے 47 تاریخوں پر سیٹلائٹ تصویروں میں راوی کا رنگ لاہور سے نیچے، اوپر کے مقابلے میں گہرا تھا، اکتوبر کی ایک عام تاریخ پر 26%، اور اس میں کوئی واضح رجحان نہیں۔ یہ کمی تقریباً وہیں سے شروع ہوتی ہے جہاں محمود بوٹی کی طرف سے ایک نالہ دریا میں گرتا ہے۔ یہ رنگ کا بنیادی ریکارڈ ہے، آلودگی کا نہیں، تاکہ سیوریج اور صنعتی اخراج پر اقدامات کو پرکھا جا سکے۔",
        "hi": "2018 से 2026 तक कम बादल वाली 49 में से 47 तारीख़ों पर सैटेलाइट तस्वीरों में रावी का रंग लाहौर के नीचे, ऊपर के मुक़ाबले गहरा था, अक्टूबर की एक आम तारीख़ पर 26%, और इसमें कोई साफ़ रुझान नहीं है। यह गिरावट लगभग वहीं से शुरू होती है जहाँ महमूद बूटी की तरफ़ से एक नाला नदी में गिरता है। यह रंग का आधार रिकॉर्ड है, प्रदूषण का नहीं, ताकि सीवेज और औद्योगिक गंदे पानी पर उठाए गए क़दमों को परखा जा सके।"}),
    ("/report/landfill-methane/", "2026-11-21", "Satellites repeatedly detect methane over Lahore's Lakhodair landfill, but none reported at nearby Mehmood Booti", {
        "en": "A methane plume was reported over Lahore's Lakhodair landfill in 11 of 12 satellite scenes since 2023, and none near the Mehmood Booti dump in the same scenes, 10 of them after capping began there. That does not show Mehmood Booti emits nothing, or that the capping is the reason.",
        "ur": "2023 سے اب تک لاہور کے لکھو ڈیر لینڈ فل کی 12 میں سے 11 سیٹلائٹ تصویروں میں میتھین کا غبار رپورٹ ہوا، اور انہی تصویروں میں محمود بوٹی کے ڈمپ کے قریب کوئی نہیں؛ ان میں سے 10 وہاں ڈھانپنے کا کام شروع ہونے کے بعد کی ہیں۔ اس سے یہ ثابت نہیں ہوتا کہ محمود بوٹی سے کچھ خارج نہیں ہو رہا، یا یہ کہ وجہ ڈھانپنے کا کام ہے۔",
        "hi": "2023 से अब तक लाहौर के लखोडेर लैंडफ़िल की 12 में से 11 सैटेलाइट तस्वीरों में मीथेन का गुबार रिपोर्ट हुआ, और इन्हीं तस्वीरों में महमूद बूटी के कूड़ाघर के पास कोई नहीं; इनमें से 10 वहाँ ढकने का काम शुरू होने के बाद की हैं। इससे यह साबित नहीं होता कि महमूद बूटी से कुछ नहीं निकल रहा, या यह कि वजह ढकने का काम है।"}),
    ("/report/punjab-rain-nov-2026/", "2026-11-16", "Lahore got a trace of rain, Faisalabad and Multan none. Their air improved anyway", {
        "en": "The rain of 10 to 14 November stayed mostly in the hills: at least 31 mm at Murree, a trace at Lahore, none at Faisalabad and Multan. Yet IQAir's Lahore figure fell from 400 to 112 overnight on 12–13 November, the windiest of six nights at five airports, and stayed below 200 for 16 hours before going back above.",
        "ur": "10 سے 14 نومبر کی بارش زیادہ تر پہاڑوں تک رہی: مری میں کم از کم 31 ملی میٹر، لاہور میں برائے نام، فیصل آباد اور ملتان میں بالکل نہیں۔ پھر بھی 12 اور 13 نومبر کی درمیانی رات IQAir پر لاہور کا عدد 400 سے گر کر 112 رہ گیا؛ پانچ ہوائی اڈوں پر یہ چھ راتوں میں سب سے تیز ہوا والی رات تھی۔ یہ عدد 16 گھنٹے 200 سے نیچے رہ کر دوبارہ اوپر چلا گیا۔",
        "hi": "10 से 14 नवंबर की बारिश ज़्यादातर पहाड़ों तक रही: मरी में कम से कम 31 मिमी, लाहौर में नाममात्र, फ़ैसलाबाद और मुल्तान में बिल्कुल नहीं। फिर भी 12 और 13 नवंबर की दरमियानी रात IQAir पर लाहौर का आंकड़ा 400 से गिरकर 112 रह गया; पाँच हवाई अड्डों पर यह छह रातों में सबसे तेज़ हवा वाली रात थी। यह आंकड़ा 16 घंटे 200 से नीचे रहकर फिर ऊपर चला गया।"}),
    ("/report/delhi-smog-fires/", "2026-11-11", "Delhi's air is polluted all year. Autumn crop fires add to it", {
        "en": "Delhi's government monitors averaged 92 µg/m³ of PM2.5 over the past 12 months, more than twice India's annual standard, and December–January was about as polluted as the crop-burning weeks. In late October and early November, days with more fire detections upwind had higher PM2.5. The data cannot say what percentage of Delhi's pollution comes from the fires.",
        "ur": "دہلی کے سرکاری مانیٹروں پر پچھلے بارہ مہینوں میں PM2.5 کی اوسط 92 µg/m³ رہی، جو ہندوستان کے سالانہ معیار کے دگنے سے بھی زیادہ ہے، اور دسمبر–جنوری تقریباً اتنے ہی آلودہ رہے جتنے فصلیں جلانے والے ہفتے۔ اکتوبر کے آخر اور نومبر کے شروع میں، جن دنوں ہوا کے راستے میں آگ کے مقامات زیادہ تھے، PM2.5 بھی زیادہ رہا۔ یہ ڈیٹا یہ نہیں بتا سکتا کہ دہلی کی آلودگی کا کتنے فیصد حصہ ان آگوں سے آتا ہے۔",
        "hi": "दिल्ली के सरकारी मॉनिटरों पर पिछले बारह महीनों में PM2.5 का औसत 92 µg/m³ रहा, जो भारत के सालाना मानक के दोगुने से भी ज़्यादा है, और दिसंबर–जनवरी लगभग उतने ही प्रदूषित रहे जितने पराली जलाने वाले हफ़्ते। अक्टूबर के आख़िर और नवंबर की शुरुआत में, जिन दिनों हवा के रास्ते में आग के निशान ज़्यादा थे, PM2.5 भी ज़्यादा रहा। यह डेटा यह नहीं बता सकता कि दिल्ली के प्रदूषण का कितने प्रतिशत हिस्सा इन आगों से आता है।"}),
    ("/report/lahore-morning-after-diwali/", "2026-11-09", "Satellites saw the season's biggest fire day so far, and Diwali fireworks added to the smoke", {
        "en": "On Diwali, 8 November, satellites picked up 2,859 fire spots in the two Punjabs, the season's highest so far, a coincidence not seen since at least 2019. Private sensors in Delhi passed AQI 1,000 that night, and Lahore's air rose after midnight to 398.5 µg/m³ of PM2.5 by 9 am Monday. The data cannot separate fireworks, crop fires and the cities' own pollution.",
        "ur": "دیوالی، 8 نومبر کو سیٹلائٹ نے دونوں پنجابوں میں آگ کے 2,859 مقامات دیکھے، جو اس سیزن میں اب تک سب سے زیادہ ہیں؛ 2019 کے بعد ایسا پہلی بار ہوا۔ اسی رات دہلی کے نجی سینسر AQI 1,000 سے اوپر گئے، اور لاہور کی فضا آدھی رات کے بعد بگڑ کر پیر صبح 9 بجے PM2.5 کے 398.5 µg/m³ تک پہنچ گئی۔ یہ اعداد و شمار آتش بازی، فصلوں کی آگ اور شہروں کی اپنی آلودگی کا حصہ الگ نہیں کر سکتے۔",
        "hi": "दिवाली, 8 नवंबर को सैटेलाइटों ने दोनों पंजाबों में आग के 2,859 निशान पकड़े, जो इस सीज़न में अब तक सबसे ज़्यादा हैं; 2019 के बाद ऐसा पहली बार हुआ। उसी रात दिल्ली के निजी सेंसर AQI 1,000 के पार गए, और लाहौर की हवा आधी रात के बाद बिगड़कर सोमवार सुबह 9 बजे PM2.5 के 398.5 µg/m³ तक पहुँच गई। ये आंकड़े आतिशबाज़ी, पराली की आग और शहरों के अपने प्रदूषण का हिस्सा अलग नहीं कर सकते।"}),
    ("/report/lahore-smog-sources/", "2026-11-02", "Lahore's smog: the year-round baseline, and what changes in October", {
        "en": "Lahore's fine-particle pollution was above Pakistan's 24-hour standard in every month of the past year. In October and November the air it mixes into gets shallower, and crop fires break out around the city, on top of that year-round baseline.",
        "ur": "گزشتہ ایک سال میں لاہور میں باریک ذرات کی آلودگی ہر مہینے پاکستان کی 24 گھنٹے کی مقررہ حد سے اوپر رہی۔ اکتوبر اور نومبر میں سال بھر کی اس آلودگی پر مزید دو چیزیں آ جاتی ہیں: ہوا کی جس تہہ میں دھواں پھیلتا ہے وہ پتلی ہو جاتی ہے، اور شہر کے ارد گرد فصلوں کو آگ لگنے لگتی ہے۔",
        "hi": "पिछले एक साल में लाहौर में बारीक कणों का प्रदूषण हर महीने पाकिस्तान की 24 घंटे की सीमा से ऊपर रहा। अक्टूबर और नवंबर में, साल भर के इस बुनियादी प्रदूषण के ऊपर, हवा की वह परत पतली हो जाती है जिसमें धुआँ घुलता है, और शहर के आसपास खेतों में आग लगने लगती है।"}),
    ("/report/madhya-pradesh-indian-punjab-fire-spots/", "2026-10-28", "Madhya Pradesh overtakes Indian Punjab: satellite fire spots in October, 2019–2026", {
        "en": "From 1 to 24 October 2026 Madhya Pradesh had its most satellite fire spots in eight years, and Indian Punjab and Haryana their fewest.",
        "ur": "1 سے 24 اکتوبر 2026 کے دوران مدھیہ پردیش میں سیٹلائٹ سے دیکھے گئے آگ کے مقامات آٹھ برسوں میں سب سے زیادہ رہے، جبکہ ہندوستانی پنجاب اور ہریانہ میں سب سے کم۔",
        "hi": "1 से 24 अक्टूबर 2026 के बीच मध्य प्रदेश में आठ साल में सबसे ज़्यादा आग की जगहें उपग्रह से दिखीं, जबकि भारतीय पंजाब और हरियाणा में सबसे कम।"}),
    ("/report/two-punjabs/", "2026-10-20", "Two Punjabs: seven seasons of crop fires", {
        "en": "Satellite-seen crop fires fell 95% in Indian Punjab since 2021 but not in Pakistani Punjab, which has had more since 2024. Checked against India's official counts, with district tables and why fire counts undercount.",
        "ur": "2021 کے بعد ہندوستانی پنجاب میں سیٹلائٹ کو نظر آنے والی آگ 95% کم ہو گئی، مگر پاکستانی پنجاب میں کم نہیں ہوئی، جہاں 2024 سے ہندوستانی پنجاب سے زیادہ آگ دیکھی جا رہی ہے۔ رپورٹ میں ہندوستان کے سرکاری اعداد سے جانچ، اضلاع کی فہرست، اور یہ وضاحت بھی ہے کہ آگ کی گنتی اصل سے کم کیوں ہوتی ہے۔",
        "hi": "2021 के बाद भारतीय पंजाब में उपग्रह को दिखने वाली आग 95% घट गई, लेकिन पाकिस्तानी पंजाब में नहीं घटी, जहाँ 2024 से ज़्यादा आग दिख रही है। साथ में भारत के सरकारी आँकड़ों से जाँच, ज़िलों की तालिकाएँ, और यह कि आग की गिनती असल से कम क्यों रहती है।"}),
    ("/report/", "2026-09-15", "Lahore & Islamabad Air Ledger", {
        "en": "24 months of PM2.5 and AQI in Lahore and Islamabad side by side: monthly IQAir data, sources, health impact and projections. In English, with a PDF.",
        "ur": "لاہور اور اسلام آباد میں 24 مہینوں کا PM2.5 اور AQI، ایک ساتھ: IQAir کا ماہانہ ڈیٹا، آلودگی کے ذرائع، صحت پر اثر اور آئندہ کے اندازے۔ انگریزی میں، PDF کے ساتھ۔",
        "hi": "लाहौर और इस्लामाबाद के 24 महीनों के PM2.5 और AQI की आमने-सामने तुलना: IQAir का मासिक डेटा, प्रदूषण के स्रोत, सेहत पर असर और आगे के अनुमान। अंग्रेज़ी में, PDF के साथ।"}),
]


def film_link(path, lang):
    film = FILMS.get(path.rstrip("/").split("/")[-1])
    if not film:
        return ""
    minutes = film["seconds"] // 60
    text = {"en": f"{minutes} min", "ur": f"{minutes} منٹ", "hi": f"{minutes} मिनट"}[lang]
    target = f"?lang={lang}#film" + ("" if lang == "en" else f"-{lang}")
    watch = {"en": "Watch the report", "ur": "رپورٹ دیکھیے", "hi": "रिपोर्ट देखें"}[lang]
    return (f' <a class="film-link" href="{path}{target}" aria-label="{watch} · {text}">'
            f'<span aria-hidden="true">▶</span> {text}</a>')


def reports_page():
    head = {"en": ("Reports", "Longer pieces built from HamariHawa's data, newest first."),
            "ur": ("رپورٹس", "ہماری ہوا کے ڈیٹا سے تیار کی گئی تفصیلی رپورٹس، تازہ ترین سب سے اوپر۔"),
            "hi": ("रिपोर्ट", "हमारी हवा के डेटा पर आधारित विस्तृत रिपोर्टें, सबसे नई सबसे ऊपर।")}
    arts = {l: f'  <h1>{head[l][0]}</h1>\n  <p class="lede">{head[l][1]}</p>\n' + "\n".join(
        f'  <section class="entry"><time datetime="{d}">{fmt_date(d, l)}</time>{film_link(p, l)}<h2><a href="{p}">{html.escape(t)}</a></h2><p>{s[l]}</p></section>'
        for p, d, t, s in REPORTS) for l in LANGS}
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "@id": f"{SITE}/reports/#page", "name": "HamariHawa reports",
              "url": f"{SITE}/reports/", "inLanguage": ["en", "ur", "hi"], "publisher": ORG,
              "hasPart": [{"@type": "Report", "name": t, "url": f"{SITE}{p}", "datePublished": d} for p, d, t, _ in REPORTS]}
    out = page("/reports/", "Reports", "HamariHawa's reports on air pollution and crop fires in Pakistan and India: the season's biggest fire day so far and Diwali fireworks (Lahore and Delhi, 8-9 Nov 2026), Lahore's smog source by source (2026), Madhya Pradesh overtakes Indian Punjab (October fire spots 2019-2026), Two Punjabs (crop fires 2019-2025) and the Lahore & Islamabad Air Ledger.",
               arts, jsonld, extra_head="""<style>
  .doc .film-link { display: inline-flex; align-items: center; gap: 6px; margin-inline-start: 10px;
    padding: 2px 9px; background: #fff0e9; border-radius: 20px; color: #a33117;
    text-decoration: none; font-size: 14px; font-weight: 600; }
  .film-link span { font: 11px var(--sans); }
  .film-link:hover, .film-link:focus-visible { text-decoration: underline; }
</style>
""")
    os.makedirs(os.path.join(PUB, "reports"), exist_ok=True)
    open(os.path.join(PUB, "reports", "index.html"), "w", encoding="utf-8").write(out)
    print("reports page written")


# The cities with air cards. data/cities.json is the list to edit; this writes the browser's copy
# (site/public/cities.js) and the Worker's (site/src/cities.json, used by the /air/ pages and the KML), adding
# what each city page says about the ground around it: pollution sources within 50 km and the nearest cities.
NEAR_KM = 50


def _km(a, b):
    import math
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


_CELLS, _BORDERS = {}, []


def country_at(lat, lon):
    """PK or IN for a point: the 0.25-degree country cell, or the country outlines where a border runs through it."""
    if not _CELLS:
        _CELLS.update(json.load(open(os.path.join(ROOT, "data", "places", "countries.json"))))
        import sys
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import geo
        _BORDERS.append(geo.Borders.load(os.path.join(ROOT, "data", "places", "borders.json")))
    c = _CELLS.get(f"{math.floor(lat * 4)}_{math.floor(lon * 4)}")
    if c in ("PK", "IN"):
        return c
    inside = _BORDERS[0].which(lat, lon)
    return inside[0] if len(inside) == 1 else None  # both outlines claim Kashmir: left unassigned


SURVEY_KM = 150  # a city with surveyed kilns this close is inside the kiln survey's area (the Indus-Gangetic plain)
SITES_JSON = os.path.join(PUB, "sources", "sites.json")


def city_sources(here, kinds):
    """What the city pages list about the ground within NEAR_KM, on either side of the border, from the
    canonical site lists (sources/sites.json: Carbon Mapper methane and CO2 sources joined to OSM names, and
    the always-hot sites not already counted as one of those) plus the OSM layers and the kiln surveys.
    Lists hold measured or mapped evidence; nothing here is a share of a city's pollution."""
    sites = json.load(open(SITES_JSON, encoding="utf-8"))
    near = lambda items, km=NEAR_KM: [(it, _km(here, (it["lat"], it["lon"]) if isinstance(it, dict) else it)) for it in items
                                      if abs((it["lat"] if isinstance(it, dict) else it[0]) - here[0]) < km / 100 + 0.1
                                      and abs((it["lon"] if isinstance(it, dict) else it[1]) - here[1]) < km / 85 + 0.1]
    within = lambda items, km=NEAR_KM: [(it, d) for it, d in near(items, km) if d <= km]
    split = lambda hits: {"pk": sum(1 for it, _ in hits if (it.get("cc") if isinstance(it, dict) else None) == "PK"),
                          "in": sum(1 for it, _ in hits if (it.get("cc") if isinstance(it, dict) else None) == "IN")}
    ch4 = sorted(((it, d) for it, d in within(sites["landfills"]) if it.get("gas") == "CH4" and (it.get("rate") or 0) > 0), key=lambda x: -x[0]["rate"])
    # Carbon Mapper can list one facility as several sources (Dadri, Attock Cement): one row per name, summed.
    co2, byname = [], {}
    for it, d in within(sites["plants"]):
        if (it.get("co2_t_h") or 0) <= 0:
            continue
        k = it["name"] if not it.get("unnamed") else (it["lat"], it["lon"])
        if k in byname:
            byname[k][0]["co2_t_h"] += it["co2_t_h"]
            byname[k][0]["plumes"] += it["plumes"]
        else:
            byname[k] = [dict(it), d]
            co2.append(byname[k])
    co2 = sorted(((it, d) for it, d in co2), key=lambda x: -x[0]["co2_t_h"])
    hot = sorted(within(sites["hot"]), key=lambda x: -x[0]["days"])
    mw = lambda it: float(re.sub(r"[^0-9.]", "", it[4] or "0") or 0)
    fossil = sorted(within(kinds["plants"]), key=lambda x: -mw(x[0]))
    kilns = within(kinds["kilns"])
    est = [it for it, _ in kilns if it[3] is not None]
    survey = bool(kilns) or any(True for _ in within(kinds["kilns"], SURVEY_KM))
    kcc = lambda it: country_at(it[0], it[1])
    return {
        "ch4": {"n": len(ch4), "kg_h": sum(it["rate"] for it, _ in ch4), **split(ch4),
                "top": [[it["name"], it["rate"], it["plumes"], it["persistence"], it["last"], it["cc"], round(d), it.get("district", "")] for it, d in ch4[:5]]},
        "co2": {"n": len(co2), "t_h": round(sum(it["co2_t_h"] for it, _ in co2)), **split(co2),
                "top": [[it["name"], it["kind"], it["co2_t_h"], it["cc"], round(d)] for it, d in co2[:5]]},
        "fossil": {"n": len(fossil), **{f: sum(1 for it, _ in fossil if it[2] == f) for f in ("coal", "gas", "oil")},
                   "top": [[it[3], it[2], mw(it) or None, round(d)] for it, d in fossil[:4] if it[3]]},
        "industry": {"n": len(within(kinds["industry"]))},
        "hot": {"n": len(hot), **split(hot), "top": [[it["name"], it["days"], it["cc"], round(d)] for it, d in hot[:3]]},
        "kilns": {"n": len(kilns), "survey": survey, "pk": sum(1 for it, _ in kilns if kcc(it) == "PK"), "in": sum(1 for it, _ in kilns if kcc(it) == "IN"),
                  "zigzag": round(100 * sum(1 for it, _ in kilns if it[2] == 2) / len(kilns)) if kilns else None,
                  "est": len(est), "pm25_t_day": round(sum(it[3] for it in est) / 1000, 1) if est else None},
    }


def _deg(a, b):
    """Bearing from a to b in degrees (0 = north), for naming which way a site lies from the centre."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return round((math.degrees(math.atan2(y, x)) + 360) % 360)


def city_pins_and_map(here, kinds, towns):
    """Two things for the city page's pictures: "pins", the places it shows from above (the landfill with the
    most measured methane, the largest fossil-fuel plant and the densest patch of brick kilns), each with its
    distance and bearing from the centre; and "map", every mapped source within NEAR_KM for the page's sources
    map (written to public/sources/city/<id>.json, so visitors never load the region-wide lists)."""
    sites = json.load(open(SITES_JSON, encoding="utf-8"))
    box = lambda la, lo: abs(la - here[0]) < 0.5 and abs(lo - here[1]) < 0.6
    near = lambda la, lo: box(la, lo) and _km(here, (la, lo)) <= NEAR_KM
    r4 = lambda v: round(v, 4)
    kilns = [k for k in kinds["kilns"] if near(k[0], k[1])]
    plants = [p for p in kinds["plants"] if near(p[0], p[1])]
    mw = lambda it: float(re.sub(r"[^0-9.]", "", it[4] or "0") or 0)
    named = [l for l in sites["landfills"] if near(l["lat"], l["lon"])]
    landfills = [[r4(l["lat"]), r4(l["lon"]), "" if l.get("unnamed") else l["name"], l.get("rate") or 0, l.get("heatDays") or 0] for l in named]
    for o in kinds["landfills"]:  # OSM dumps not already in the canonical list (1 km apart)
        if near(o[0], o[1]) and not any(_km((o[0], o[1]), (l[0], l[1])) < 1 for l in landfills):
            landfills.append([r4(o[0]), r4(o[1]), o[2] or "", 0, 0])
    hot = [[r4(h["lat"]), r4(h["lon"]), h["days"], "" if h.get("unnamed") else h["name"]] for h in sites["hot"] if near(h["lat"], h["lon"])]
    industry = [[r4(i[0]), r4(i[1]), i[3]] for i in kinds["industry"] if near(i[0], i[1])]
    plist = [[r4(p[0]), r4(p[1]), p[2], p[3] or "", mw(p) or None, 0] for p in plants]
    # Plants and factories Carbon Mapper measured CO2 from: added to a mapped plant within 1 km, or as their own site.
    for c in sites["plants"]:
        if (c.get("co2_t_h") or 0) <= 0 or not near(c["lat"], c["lon"]):
            continue
        hit = next((q for q in plist if _km((q[0], q[1]), (c["lat"], c["lon"])) < 1), None)
        if hit:
            hit[5] += c["co2_t_h"]
        else:
            plist.append([r4(c["lat"]), r4(c["lon"]), c.get("kind") or "industry", "" if c.get("unnamed") else c["name"], None, c["co2_t_h"]])
    m = {"k": [[r4(k[0]), r4(k[1]), k[2]] for k in kilns], "p": plist, "l": landfills, "i": industry, "h": hot}
    pin = lambda la, lo, name: {"lat": r4(la), "lon": r4(lo), "name": name, "km": round(_km(here, (la, lo))), "deg": _deg(here, (la, lo))}
    pins = {}
    ch4 = sorted((l for l in named if l.get("gas") == "CH4" and (l.get("rate") or 0) > 0), key=lambda l: -l["rate"])
    if ch4:
        pins["landfill"] = pin(ch4[0]["lat"], ch4[0]["lon"], ch4[0]["name"])
    big = sorted((p for p in plants if p[3] and mw(p)), key=lambda p: -mw(p))
    if big:
        pins["plant"] = pin(big[0][0], big[0][1], big[0][3])
    if kilns:  # the 1.5 km cell holding the most kilns, if it holds at least 4
        cells = {}
        for k in kilns:
            cells.setdefault((round(k[0] / 0.015), round(k[1] / 0.015)), []).append(k)
        best = max(cells.values(), key=len)
        if len(best) >= 4:
            la, lo = sum(k[0] for k in best) / len(best), sum(k[1] for k in best) / len(best)
            town = min(towns, key=lambda t: _km((la, lo), (t[0], t[1])))
            pins["kilns"] = {**pin(la, lo, town[2]), "n": len(best), "town_km": round(_km((la, lo), (town[0], town[1])))}
    return pins, m


def city_ranks(worker):
    """Rank each city among the 58 on each measure, largest first (1 = most). Ties share a rank; a city with
    none gets no rank, and kilns are ranked only inside the kiln survey's area. Each methane record also gets
    its place among every Carbon Mapper landfill record with a rate in Pakistan and India."""
    measures = {"ch4": lambda s: s["ch4"]["kg_h"], "co2": lambda s: s["co2"]["t_h"], "hot": lambda s: s["hot"]["n"],
                "industry": lambda s: s["industry"]["n"], "kilns": lambda s: s["kilns"]["n"] if s["kilns"]["survey"] else 0,
                "fossil": lambda s: s["fossil"]["n"]}
    for k, f in measures.items():
        vals = sorted({f(w["src"]) for w in worker if f(w["src"]) > 0}, reverse=True)
        for w in worker:
            v = f(w["src"])
            w["src"].setdefault("rank", {})[k] = (1 + sum(1 for x in worker if f(x["src"]) > v)) if v > 0 else None
        for w in worker:
            w["src"].setdefault("ranked", {})[k] = sum(1 for x in worker if f(x["src"]) > 0)
    rates = sorted((it["rate"] for it in json.load(open(SITES_JSON, encoding="utf-8"))["landfills"]
                    if it.get("gas") == "CH4" and (it.get("rate") or 0) > 0), reverse=True)
    for w in worker:
        w["src"]["ch4"]["of"] = len(rates)
        for rec in w["src"]["ch4"]["top"]:
            rec.append(1 + sum(1 for r in rates if r > rec[1]))


def cities():
    cs = json.load(open(os.path.join(ROOT, "data", "cities.json"), encoding="utf-8"))
    src = lambda f: json.load(open(os.path.join(PUB, "sources", f), encoding="utf-8"))["items"]
    kinds = {"kilns": src("kilns.json"), "plants": src("plants.json"), "industry": src("osm-industrial.json"), "landfills": src("osm-landfill.json")}
    towns = json.load(open(os.path.join(PUB, "sources", "towns.json"), encoding="utf-8"))
    mapdir = os.path.join(PUB, "sources", "city")
    os.makedirs(mapdir, exist_ok=True)
    worker = []
    for c in cs:
        here = (c["lat"], c["lon"])
        pins, srcmap = city_pins_and_map(here, kinds, towns)
        open(os.path.join(mapdir, f"{c['id']}.json"), "w", encoding="utf-8").write(json.dumps(srcmap, ensure_ascii=False, separators=(",", ":")))
        near = {}
        for k, items in kinds.items():
            # A cheap box test first: 50 km is under half a degree everywhere in the region.
            hits = [it for it in items if abs(it[0] - here[0]) < 0.5 and abs(it[1] - here[1]) < 0.6 and _km(here, it) <= NEAR_KM]
            near[k] = len(hits)
            if k == "plants":
                near["plantNames"] = [it[3] for it in sorted(hits, key=lambda it: -float(re.sub(r"[^0-9.]", "", it[4] or "0") or 0)) if it[3]][:3]
        others = sorted((x for x in cs if x["id"] != c["id"]), key=lambda x: _km(here, (x["lat"], x["lon"])))[:4]
        worker.append({**{k: c[k] for k in ("id", "cc", "lat", "lon", "pop", "name")}, "near": near,
                       "nearby": [[x["id"], round(_km(here, (x["lat"], x["lon"])))] for x in others],
                       "src": city_sources(here, kinds), "pins": pins, "mapped": {"landfills": len(srcmap["l"])}})
    city_ranks(worker)
    open(os.path.join(ROOT, "site", "src", "cities.json"), "w", encoding="utf-8").write(
        "[\n" + ",\n".join(json.dumps(w, ensure_ascii=False, separators=(",", ":")) for w in worker) + "\n]\n")
    js = ["// Cities shown in the health section. Generated by scripts/build-pages.py from data/cities.json; edit that file.",
          "// pop: approximate urban population (Pakistan 2023 census city/district figures, Sukkur and Abbottabad estimated;",
          "// India 2026 urban-agglomeration estimates).",
          "// cdr: crude death rate per 1,000 per year (Pakistan ~6.5, World Bank 2023; India 6.8, SRS 2022).",
          "window.HH_CITIES = ["]
    for c in cs:
        n = c["name"]
        js.append(f'  {{ id: "{c["id"]}", cc: "{c["cc"]}", lat: {c["lat"]}, lon: {c["lon"]}, pop: {c["pop"]}, cdr: {c["cdr"]}, '
                  f'name: {{ en: "{n["en"]}", ur: "{n["ur"]}", hi: "{n["hi"]}" }} }},')
    js.append("];")
    open(os.path.join(PUB, "cities.js"), "w", encoding="utf-8").write("\n".join(js) + "\n")
    print(f"cities: {len(cs)}")


def worker_shell():
    """The page shell for pages the Worker renders from KV (daily fires, districts), with @@MARKERS@@
    for it to fill. Written to site/src/shell.html, which the Worker imports as text."""
    out = page("@@PATH@@", "@@TITLE@@", "@@DESC@@", {l: f"@@BODY_{l}@@" for l in LANGS}, "@@JSONLD@@",
               extra_head="@@HEAD@@", scripts="@@SCRIPTS@@", wide=True, current="trends")
    open(os.path.join(ROOT, "site", "src", "shell.html"), "w", encoding="utf-8").write(out)
    print("worker shell written")


# Sitemap: one entry per page, with the date its source last changed in git. The trilingual
# pages carry all three languages in one URL (the toggle is client-side), so there are no
# hreflang alternates: ?lang= URLs would only canonicalise back to the bare URL.
SITEMAP = [  # (path, source files whose last commit dates the page, changefreq, priority, trilingual)
    ("/", ["site/public/index.html", "site/public/app.js", "site/public/i18n.js"], "hourly", "1.0", True),
    ("/sites/", ["site/public/sites/index.html", "site/public/sites/sites.js", "site/public/sources/sites.json"], "daily", "0.9", True),
    ("/trends/", ["scripts/pages/trends-en.html", "site/public/trends/trends.js"], "daily", "0.8", True),
    ("/report/lahore-shutdowns-generators/", ["scripts/reports/lahore-shutdowns-generators/article.en.html", "site/public/report/lahore-shutdowns-generators/data.json"], "monthly", "0.8", True),
    ("/report/lahore-still-air-nov-2026/", ["scripts/reports/lahore-still-air-nov-2026/article.en.html", "site/public/report/lahore-still-air-nov-2026/data.json"], "monthly", "0.8", True),
    ("/report/ravi-drains/", ["scripts/reports/ravi-drains/article.en.html", "site/public/report/ravi-drains/data.json"], "monthly", "0.8", True),
    ("/report/landfill-methane/", ["scripts/reports/landfill-methane/article.en.html", "site/public/report/landfill-methane/data.json"], "monthly", "0.8", True),
    ("/report/punjab-rain-nov-2026/", ["scripts/reports/punjab-rain-nov-2026/article.en.html", "site/public/report/punjab-rain-nov-2026/data.json"], "monthly", "0.8", True),
    ("/report/delhi-smog-fires/", ["scripts/reports/delhi-smog-fires/article.en.html", "site/public/report/delhi-smog-fires/data.json"], "monthly", "0.8", True),
    ("/report/lahore-morning-after-diwali/", ["scripts/reports/lahore-morning-after-diwali/article.en.html", "site/public/report/lahore-morning-after-diwali/data.json"], "monthly", "0.8", True),
    ("/report/lahore-smog-sources/", ["scripts/reports/lahore-smog-sources/article.en.html", "site/public/report/lahore-smog-sources/data.json"], "monthly", "0.8", True),
    ("/report/madhya-pradesh-indian-punjab-fire-spots/", ["scripts/reports/madhya-pradesh-indian-punjab-fire-spots/article.en.html", "site/public/report/madhya-pradesh-indian-punjab-fire-spots/data.json"], "monthly", "0.8", True),
    ("/report/two-punjabs/", ["scripts/build-report-punjabs.py", "site/public/report/two-punjabs/seasons.json"], "monthly", "0.8", True),
    ("/data/", ["scripts/pages/data-en.html"], "monthly", "0.7", True),
    ("/updates/", ["site/public/updates/updates.json"], "weekly", "0.7", True),
    ("/reports/", ["scripts/build-pages.py"], "monthly", "0.6", True),
    ("/about/", ["site/public/about/index.html"], "monthly", "0.6", True),
    ("/report/", ["site/public/report/index.html"], "yearly", "0.5", False),
]


def last_changed(files):
    """Newest commit date (YYYY-MM-DD) among files; today for anything changed but not yet committed."""
    import subprocess
    dates = []
    for f in files:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if dirty:
            dates.append(date.today().isoformat())
            continue
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if out:
            dates.append(out)
    return max(dates) if dates else date.today().isoformat()


# The pollution sites directory draws its cards in the browser from sources/sites.json. Without
# them in the HTML, search engines see an almost empty page, so the top cards of each section are
# written in here in English; sites.js replaces them once the data has loaded.
SITES_SECTIONS = [
    ("landfills", "Landfills leaking methane or burning",
     "Rotting rubbish releases methane, a strong greenhouse gas, and dumps often smoulder, adding smoke and toxic fumes for the people living around them.",
     "Methane plumes: Carbon Mapper (satellite and aircraft, 2022–2026). Fires: NASA FIRMS 2025. Names: OpenStreetMap."),
    ("plants", "Power and industrial plants",
     "Coal and gas plants and heavy industry, ranked by the carbon dioxide plume satellites measured. The same chimneys release NO₂ and sulphur dioxide.",
     "CO₂ plumes: Carbon Mapper. Names: OpenStreetMap power plants and industrial estates."),
    ("hot", "Always-hot industrial sites",
     "Places NASA's fire satellites saw hot on many days through the year: gas flares, furnaces, cement and steel works, refineries. Not crop fires, which move with the seasons.",
     "NASA FIRMS VIIRS 2025 archive: spots hot on 20+ days, or flagged by NASA as static land sources."),
    ("kilns", "Brick-kiln belts",
     "Districts with the most brick kilns. Old fixed-chimney kilns burn coal, rubber and waste and are among the dirtiest sources near cities; zigzag kilns cut smoke sharply. The kiln survey covers the Indo-Gangetic plain, from Pakistani Punjab to Bangladesh, so kilns elsewhere in Pakistan and India aren't counted.",
     "Kiln locations: SentinelKilnDB (IIT Gandhinagar) and the Pakistan IGP kiln dataset, from Sentinel-2 images. PM2.5 estimates: Pakistan dataset, firing season."),
]
SITES_SHOW = 12
FUEL = {"coal": "Coal power plant", "gas": "Gas power plant", "oil": "Oil-fired power plant", "power": "Power plant", "industry": "Industrial plant"}


def sites_page():
    from html import escape as esc
    data = json.load(open(os.path.join(PUB, "sources", "sites.json"), encoding="utf-8"))
    nf = lambda n: f"{n:,}" if isinstance(n, int) else f"{n:,.3f}".rstrip("0").rstrip(".")
    country = {"PK": "Pakistan", "IN": "India"}

    def loc(x):
        out = []
        for v in (x.get("district"), x.get("state"), country.get(x["cc"], "")):
            if v and v not in out:
                out.append(v)
        return ", ".join(out)

    def link(x, layer, src, z):
        return f"/#at={x['lat']},{x['lon']},{z}" + (f"&amp;layer={layer}" if layer else "") + (f"&amp;src={src}" if src else "")

    def seen(x):
        return (f"seen in {nf(x['plumes'])} plumes, {nf(x['persistence'])}% of passes "
                f"({x['first'][:4]}–{x['last'][:4]})")

    def card(i, title, where, ev, href, cc):
        return (f'<article class="site sketch" data-cc="{cc}"><span class="rank">#{i + 1}</span><h3>{esc(title)}</h3>\n'
                f'      <span class="loc">{esc(where)}</span><div class="ev">{ev}</div><a class="btn go" href="{href}">See on map →</a></article>')

    cards = {"landfills": [], "plants": [], "hot": [], "kilns": []}
    for i, x in enumerate(data["landfills"][:SITES_SHOW]):
        ev = ""
        if x["rate"]:
            ev += f"<b>{nf(x['rate'])}</b> kg/h CH₄<small>≈ {nf(x['rate'])} kg of methane an hour · {esc(seen(x))}</small>"
        if x["heatDays"]:
            ev += f"<small>🔥 burning on {nf(x['heatDays'])} days in 2025</small>"
        title = f"Landfill near {x['near']}" if x["unnamed"] else x["name"]
        cards["landfills"].append(card(i, title, loc(x), ev, link(x, "", "plumes", 14), x["cc"]))
    for i, x in enumerate(data["plants"][:SITES_SHOW]):
        title = f"Plant near {x['near']}" if x["unnamed"] else x["name"]
        ev = f"<b>{nf(x['co2_t_h'])}</b> t/h CO₂<small>≈ {nf(x['co2_t_h'])} tonnes of CO₂ an hour · {esc(seen(x))}</small>"
        cards["plants"].append(card(i, title, f"{FUEL.get(x['kind'], 'Power plant')} · {loc(x)}", ev, link(x, "traffic", "plants", 13), x["cc"]))
    for i, x in enumerate(data["hot"][:SITES_SHOW]):
        title = f"Industrial site near {x['near']}" if x["unnamed"] else x["name"]
        ev = f"<b>{nf(x['days'])}</b> days hot, across {nf(x['months'])} months of 2025"
        cards["hot"].append(card(i, title, loc(x), ev, link(x, "", "hotspots", 14), x["cc"]))
    for i, x in enumerate(data["kilnbelts"][:SITES_SHOW]):
        where = ", ".join(v for v in (x.get("state"), country.get(x["cc"], "")) if v)
        pm = f" · ≈ {nf(x['pm25_t_day'])} tonnes of PM2.5 a day in firing season (estimate)" if x.get("pm25_t_day") else ""
        ev = f"<b>{nf(x['kilns'])}</b> kilns<small>{nf(x['zigzagPct'])}% zigzag (cleaner design){pm}</small>"
        cards["kilns"].append(card(i, x["name"], where, ev, link(x, "", "kilns", 10), x["cc"]))

    total = {"landfills": len(data["landfills"]), "plants": len(data["plants"]), "hot": len(data["hot"]), "kilns": len(data["kilnbelts"])}
    html = []
    for sid, title, why, how in SITES_SECTIONS:
        more = f'\n      <a class="btn more" href="/sources/sites.json">All {nf(total[sid])} in the data file</a>' if total[sid] > SITES_SHOW else ""
        html.append(f'<section class="cat" id="{sid}"><h2>{esc(title)}</h2>\n      <p class="why">{esc(why)}</p><p class="src-note">{esc(how)}</p>\n'
                    f'      <div class="grid">{"".join(cards[sid])}</div>{more}</section>')
    path = os.path.join(PUB, "sites", "index.html")
    page_html = open(path, encoding="utf-8").read()
    a, b = "<!-- sites:start (scripts/build-pages.py) -->", "<!-- sites:end -->"
    i, j = page_html.index(a) + len(a), page_html.index(b)
    open(path, "w", encoding="utf-8").write(page_html[:i] + "\n" + "\n".join(html) + "\n" + page_html[j:])
    print("sites: prerendered", sum(len(v) for v in cards.values()), "cards")


def sitemap():
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, files, freq, prio, tri in SITEMAP:
        url = f"{SITE}{path}"
        rows.append(f"  <url><loc>{url}</loc><lastmod>{last_changed(files)}</lastmod><changefreq>{freq}</changefreq><priority>{prio}</priority></url>")
    rows.append("</urlset>")
    open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
    print(f"sitemap: {len(SITEMAP)} pages")


if __name__ == "__main__":
    data_page()
    trends_page()
    reports_page()
    updates()
    cities()
    worker_shell()
    sites_page()
    stamp_footers()
    sitemap()
