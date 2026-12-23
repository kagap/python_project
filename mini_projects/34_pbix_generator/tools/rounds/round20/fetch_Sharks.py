"""Round 20: counts of shark records from OBIS: by species and year, by square of about 1.4 degrees, by depth and water temperature. python fetch_Sharks.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "data-portfolio/1.0", "Accept": "application/json"}


def jget(url, tries=6):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180))
        except Exception as e:
            if i == tries - 1:
                raise
            print("retry", url[:120], e, flush=True)
            time.sleep(10 * (i + 1))


OUT = Path(sys.argv[1]) / "Sharks"
OUT.mkdir(parents=True, exist_ok=True)
A = "https://api.obis.org/v3/"
kinds = jget(A + "checklist?taxonid=368408&size=1000")["results"]
(OUT / "kinds.json").write_text(json.dumps(kinds), encoding="utf-8")
(OUT / "total.json").write_text(json.dumps(jget(A + "statistics?taxonid=368408")), encoding="utf-8")
sp = [k for k in kinds if k.get("taxonRank") == "Species" and k["records"] > 0]


def one(k):
    i = k["taxonID"]
    g = [[*[sum(x) / 4 for x in zip(*f["geometry"]["coordinates"][0][:4])], f["properties"]["n"]] for f in jget(f"{A}occurrence/grid/3?taxonid={i}")["features"]]
    return i, {"years": jget(f"{A}statistics/years?taxonid={i}"), "env": jget(f"{A}statistics/env?taxonid={i}"), "grid": g}


with ThreadPoolExecutor(4) as e:
    (OUT / "species.json").write_text(json.dumps(dict(e.map(one, sp))), encoding="utf-8")
print("sharks done", len(sp), flush=True)
