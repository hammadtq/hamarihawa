# Daily fire summaries from HamariHawa's archive, 1 to 29 Nov 2026, keeping the spots within 250 km of Lahore.
# python3 fetch_days.py   -> data/day-summaries/YYYY-MM-DD.json; retrieval time in data/day-summaries/RETRIEVED.txt
import json, math, os, urllib.request, datetime as D
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "data", "day-summaries"); os.makedirs(OUT, exist_ok=True)
LAT, LON = 31.5497, 74.3436
def km(a, b):
    p = math.pi / 180; x = math.sin((a - LAT) * p / 2) ** 2 + math.cos(LAT * p) * math.cos(a * p) * math.sin((b - LON) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))
d = D.date(2026, 11, 1)
while d <= D.date(2026, 11, 29):
    req = urllib.request.Request(f"https://hamarihawa.org/api/day?d={d}", headers={"User-Agent": "curl/8"})
    j = json.loads(urllib.request.urlopen(req, timeout=60).read()); F = j["fields"]; ia, io, it = F.index("lat"), F.index("lon"), F.index("t")
    near = [s for s in j["spots"] if km(s[ia], s[io]) <= 250]
    json.dump({"date": j["date"], "source": j["source"], "summary": j["summary"], "fields": F, "dict": j["dict"], "spots_within_250km_of_lahore": near}, open(os.path.join(OUT, f"{d}.json"), "w"))
    hrs = sorted(set(D.datetime.utcfromtimestamp(s[it] / 1000 + 5 * 3600).hour for s in near))
    print(d, len(near), "hours PKT:", hrs)
    d += D.timedelta(1)
open(os.path.join(OUT, "RETRIEVED.txt"), "w").write(D.datetime.now(D.timezone.utc).isoformat() + "\n")
