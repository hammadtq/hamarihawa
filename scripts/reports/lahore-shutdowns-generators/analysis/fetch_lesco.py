import datetime as dt, urllib.request, urllib.parse, os, time, sys
base = "https://www.lesco.gov.pk/Notice_files/SDLS/"
out = "data/pdf"
start, end = dt.date(2026, 9, 15), dt.date(2026, 12, 18)
def names(d):
    f = lambda x: x.strftime("%d-%m-%Y")
    d1, d2 = d + dt.timedelta(1), d + dt.timedelta(2)
    n = [f"APPROVED SHUT DOWN ON {f(d)}.pdf"]
    for sep in (" AND ", " & ", "-", " , ", ", "):
        if d1.month == d.month:
            n.append(f"APPROVED SHUT DOWN ON {d:%d}{sep}{f(d1)}.pdf")
        n.append(f"APPROVED SHUT DOWN ON {f(d)}{sep}{f(d1)}.pdf")
    if d2.month == d.month:
        n.append(f"APPROVED SHUT DOWN ON {d:%d}-{d1:%d} AND {f(d2)}.pdf")
        n.append(f"APPROVED SHUT DOWN ON {d:%d}, {d1:%d} AND {f(d2)}.pdf")
        n.append(f"APPROVED SHUT DOWN ON {d:%d},{d1:%d} AND {f(d2)}.pdf")
        n.append(f"APPROVED SHUT DOWN ON {d:%d} {d1:%d} AND {f(d2)}.pdf")
    return n
d = start; found = []
while d <= end:
    for n in names(d):
        p = os.path.join(out, n)
        if os.path.exists(p): found.append(n); continue
        req = urllib.request.Request(base + urllib.parse.quote(n), headers={"User-Agent": "Mozilla/5.0"})
        try:
            b = urllib.request.urlopen(req, timeout=30).read()
            if b[:4] == b"%PDF":
                open(p, "wb").write(b); found.append(n); print("OK", n, len(b), flush=True)
        except Exception as e:
            pass
        time.sleep(0.15)
    d += dt.timedelta(1)
print(len(found), "files")
