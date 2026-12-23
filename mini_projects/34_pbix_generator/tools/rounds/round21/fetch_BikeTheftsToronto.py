"""Round 21: bicycle thefts reported to the Toronto Police, from its open data service. python fetch_BikeTheftsToronto.py RAW_DIR"""
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

out = Path(sys.argv[1]) / "BikeTheftsToronto"
out.mkdir(parents=True, exist_ok=True)
A = "https://www.arcgis.com/sharing/rest/content/items/a89d10d5e28444ceb0c8d1d4c0ee39cc?f=json"
B = "https://services.arcgis.com/S9th0jAJ7bqgIRjw/arcgis/rest/services/Bicycle_Thefts_Open_Data/FeatureServer/0"


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
        except Exception as e:
            print("retry", e, flush=True)
            time.sleep(8 * (i + 1))
    raise SystemExit("no answer")


def part(k):
    q = {"where": "1=1", "outFields": "*", "returnGeometry": "false", "orderByFields": "OBJECTID", "resultOffset": k, "resultRecordCount": 2000, "f": "json"}
    return [f["attributes"] for f in json.loads(get(B + "/query?" + urllib.parse.urlencode(q)))["features"]]


(out / "item.json").write_bytes(get(A))
layer = get(B + "?f=json")
(out / "layer.json").write_bytes(layer)
n = json.loads(get(B + "/query?where=1%3D1&returnCountOnly=true&f=json"))["count"]
step = min(2000, json.loads(layer)["maxRecordCount"])
assert step == 2000, step
with ThreadPoolExecutor(3) as ex:
    rows = [r for p in ex.map(part, range(0, n, step)) for r in p]
assert len(rows) == n == len({r["OBJECTID"] for r in rows}), (len(rows), n)
(out / "thefts.json").write_text(json.dumps(rows), encoding="utf-8")
print(n)
