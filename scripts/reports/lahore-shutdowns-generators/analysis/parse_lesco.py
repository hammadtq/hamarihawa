"""Extract original table cells so wrapped times, codes and status notes stay together."""
import csv
import hashlib
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pdfplumber

DATA = Path(__file__).parent / "data"
FIRST, LAST = "2026-10-26", "2026-12-16"


def tables(path):
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            yield page.extract_tables()
            page.close()


def parse(name, pages):
    date = None
    for page, groups in enumerate(pages, 1):
        for table in groups:
            for cells in table:
                r = [" ".join((cell or "").split()) for cell in cells]
                if r[0].startswith("APPROVED SHUT"):
                    date = datetime.strptime(r[0][-10:], "%d-%m-%Y").date().isoformat()
                if len(r) < 11 or not r[0].isdigit():
                    continue
                assert date and len(r) in (11, 12, 16)
                if not FIRST <= date <= LAST:
                    continue
                sr, circle, division, sub, category, code, feeder, grid, time = r[:9]
                assert circle.isdigit() and (code.isdigit() or not code)
                start, end = time.replace(" ", "").split("-")
                assert re.fullmatch(r"\d{8}", start + end)
                notes = "".join(r[9:]).replace(" ", "").upper()
                status = "listed"
                if "CANCEL" in notes:
                    status = "cancelled"
                elif "NOTAVAILED" in notes:
                    status = "not availed"
                elif date == "2026-11-28" and grid == "132 KV Model Town":
                    # The abstract on page 3 cancels the entire 24-feeder bus-bar job.
                    assert 4 <= int(sr) <= 27 and "BUS BAR" in r[-1]
                    status = "group cancellation"
                yield dict(date=date, sr=sr, cir=circle, division=division.upper(),
                           subdivision=sub, category=category, code=code, feeder=feeder,
                           grid=grid, start=start, end=end, status=status, file=name, page=page)


def build(read=tables):
    days = defaultdict(lambda: defaultdict(list))
    for line in (DATA / "lesco-files.sha256").read_text().splitlines():
        digest, name = line.split("  ")
        if name.endswith("20-09-2026.pdf"):
            continue
        path = DATA / "pdf" / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, name
        for row in parse(name, read(path)):
            days[row["date"]][name].append(row)
    rows = []
    for day, files in sorted(days.items()):
        # Four dates appear twice. Require the same identifying fields and status.
        fields = ("sr", "cir", "division", "code", "start", "end", "status")
        versions = {tuple(tuple(r[k] for k in fields) for r in v) for v in files.values()}
        assert len(versions) == 1, day
        rows.extend(files[min(files)])
    assert len(days) == 40 and len(rows) == 7179
    with (DATA / "lesco-rows.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    build()
