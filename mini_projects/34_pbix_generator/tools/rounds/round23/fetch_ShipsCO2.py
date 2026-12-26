"""Round 23: the public emission reports of THETIS-MRV (EMSA), one workbook a year. python fetch_ShipsCO2.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "ShipsCO2"
RAW.mkdir(parents=True, exist_ok=True)
API = "https://mrv.emsa.europa.eu/api/public-emission-report/"


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(API + u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(10 * (i + 1))
    raise SystemExit("no answer: " + u)


for r in json.loads(get("downloadable-files"))["results"]:
    b = get(f"reporting-period-document/binary/{r['reportingPeriod']}/{r['version']}")
    (RAW / f"mrv_{r['reportingPeriod']}.xlsx").write_bytes(b)
    print(r["fileName"], len(b), flush=True)
