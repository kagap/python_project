"""Round 20: the fire perimeters of CAL FIRE without the shapes: attributes and the centre of every fire. python fetch_CaliforniaFires.py RAW_DIR"""
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "CaliforniaFires"
RAW.mkdir(parents=True, exist_ok=True)
U = "https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/arcgis/rest/services/California_Historic_Fire_Perimeters/FeatureServer/0"


def get(path, **q):
    q["f"] = "json"
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(U + path + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "data-portfolio/1.0"}), timeout=120))
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception as e:
            print("retry", e, flush=True)
            time.sleep(8 * (i + 1))
    raise SystemExit("no answer")


(RAW / "layer.json").write_text(json.dumps(get("")), encoding="utf-8")
n = get("/query", where="1=1", returnCountOnly="true")["count"]
page = lambda o: get("/query", where="1=1", outFields="*", returnGeometry="false", returnCentroid="true", outSR=4326, orderByFields="OBJECTID", resultOffset=o, resultRecordCount=1000)["features"]
with ThreadPoolExecutor(4) as ex:
    rows = [{**f["attributes"], "lon": (f.get("centroid") or {}).get("x"), "lat": (f.get("centroid") or {}).get("y")} for p in ex.map(page, range(0, n, 1000)) for f in p]
print(n, len(rows), len({r["OBJECTID"] for r in rows}))
(RAW / "fires.json").write_text(json.dumps(rows), encoding="utf-8")
