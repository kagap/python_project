"""Round 22: the National Bridge Inventory, 23 of its columns, in pages of 10,000 bridges. python fetch_BridgesUSA.py RAW_DIR"""
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "BridgesUSA"
RAW.mkdir(parents=True, exist_ok=True)
URL = "https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/NTAD_National_Bridge_Inventory/FeatureServer/0/query"
F = "OBJECTID,STATE_CODE_001,YEAR_BUILT_027,ADT_029,OWNER_022,TOLL_020,HISTORY_037,OPEN_CLOSED_POSTED_041,SERVICE_ON_042A,SERVICE_UND_042B,STRUCTURE_KIND_043A,STRUCTURE_TYPE_043B,MAX_SPAN_LEN_MT_048,STRUCTURE_LEN_MT_049,YEAR_RECONSTRUCTED_106,BRIDGE_CONDITION,LOWEST_RATING,DECK_AREA,FUNCTIONAL_CLASS_026,FEATURES_DESC_006A,FACILITY_CARRIED_007,LATDD,LONGDD"
STEP = 10000


def one(a):
    q = {"f": "json", "where": f"OBJECTID>{a} AND OBJECTID<={a + STEP}", "outFields": F, "returnGeometry": "false", "maxRecordCountFactor": 5, "resultRecordCount": STEP}
    for i in range(5):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(URL + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read())
            r = [f["attributes"] for f in d["features"]]
            assert not d.get("exceededTransferLimit") and (len(r) == STEP or a + STEP > 624193), len(r)
            (RAW / f"p{a // STEP:03d}.json").write_text(json.dumps(r), encoding="utf-8")
            return len(r)
        except Exception as e:
            print("retry", a, repr(e)[:200], flush=True)
            time.sleep(8 * (i + 1))
    raise SystemExit(f"page {a} failed")


t = time.time()
with ThreadPoolExecutor(3) as ex:
    print(sum(ex.map(one, range(0, 624193, STEP))), "bridges", round(time.time() - t), "s")
