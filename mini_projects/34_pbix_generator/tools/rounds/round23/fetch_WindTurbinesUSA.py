"""Download the uswtdb of the USGS as one CSV. python fetch_WindTurbinesUSA.py RAW_DIR"""
import sys
import time
import urllib.request
from pathlib import Path

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
rows, off, parts = 0, 0, []
while True:
    q = urllib.request.Request(f"https://energy.usgs.gov/api/uswtdb/v1/turbines?order=case_id&limit=20000&offset={off}", headers={"User-Agent": "data-portfolio/1.0", "Accept": "text/csv"})
    t = urllib.request.urlopen(q, timeout=180).read().decode("utf-8")
    head, _, body = t.partition("\n")
    n = body.strip().count("\n") + 1 if body.strip() else 0
    parts += ([head] if not parts else []) + ([body.strip("\n")] if n else [])
    rows += n; off += 20000
    print(rows, flush=True)
    if n < 20000:
        break
    time.sleep(1)
(out / "turbines.csv").write_text("\n".join(parts), encoding="utf-8")
