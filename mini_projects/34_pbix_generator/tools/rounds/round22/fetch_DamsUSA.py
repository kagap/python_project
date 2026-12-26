"""Round 22: the National Inventory of Dams in the open copy of Esri (CC BY 4.0), without names of owners and designers. python fetch_DamsUSA.py RAW_DIR"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "DamsUSA"
RAW.mkdir(parents=True, exist_ok=True)
U = "https://services2.arcgis.com/FiaPA4ga0iQKduv3/arcgis/rest/services/NID_v1/FeatureServer/0/query?"
F = "OBJECTID,FEDERAL_ID,NAME,PRIMARY_OWNER_TYPE,LATITUDE,LONGITUDE,STATE,COUNTYSTATE,RIVER_OR_STREAM,PRIMARY_PURPOSE,PRIMARY_DAM_TYPE,NID_HEIGHT,YEAR_COMPLETED,NID_STORAGE,SURFACE_AREA,LAST_INSPECTION_DATE,HAZARD_POTENTIAL,CONDITION_ASSESSMENT,EAP_PREPARED,IS_ASSOCIATED_STRUCTURE".split(",")


def ask(**q):
    u = U + urllib.parse.urlencode({"where": "1=1", "f": "json", **q})
    for i in range(5):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120))
            if "error" not in r:
                return r
            print("retry", r["error"], flush=True)
        except Exception as e:
            print("retry", e, flush=True)
        time.sleep(5 * (i + 1))
    raise SystemExit("the server does not answer")


n = ask(returnCountOnly="true")["count"]
page = lambda o: [f["attributes"] for f in ask(outFields=",".join(F), returnGeometry="false", orderByFields="OBJECTID", resultOffset=o, resultRecordCount=2000)["features"]]
with ThreadPoolExecutor(3) as ex:
    rows = [r for p in ex.map(page, range(0, n, 2000)) for r in p]
with open(RAW / "dams.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, F)
    w.writeheader()
    w.writerows(rows)
print("expected", n, "got", len(rows), "different", len({r["OBJECTID"] for r in rows}))
