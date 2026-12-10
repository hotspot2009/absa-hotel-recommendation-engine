"""Split the base project's sample into two batches by review date, for the incremental test and the live-update demo
(build-plan A9 and Z2): 29 Jul to 1 Aug 2017, and 2 to 3 Aug 2017.

    python tools/split_sample_by_date.py data/raw/Hotel_Reviews_Sample.csv data/incoming
"""
import csv
import sys
from pathlib import Path

BATCHES = {
    "2017-07-29_to_08-01.csv": {"7/29/2017", "7/30/2017", "7/31/2017", "8/1/2017"},
    "2017-08-02_to_08-03.csv": {"8/2/2017", "8/3/2017"},
}

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
with open(src, encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    header, rows = reader.fieldnames, [r for r in reader if any((v or "").strip() for v in r.values())]
for name, dates in BATCHES.items():
    picked = [r for r in rows if r["Review_Date"].strip() in dates]
    with open(out / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, header)
        w.writeheader()
        w.writerows(picked)
    print(f"{out / name}: {len(picked)} rows")
