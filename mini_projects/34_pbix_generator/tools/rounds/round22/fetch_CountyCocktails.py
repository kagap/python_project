"""Round 22: alcohol sold by Montgomery County, Maryland, one file for each year. python fetch_CountyCocktails.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "CountyCocktails"
RAW.mkdir(parents=True, exist_ok=True)
H = "https://data.montgomerycountymd.gov/resource/v76h-r7br.csv?"


def one(k):
    q = {"$select": "count(*) as n,sum(rtl_sales) as r,sum(whs_sales) as w"} if k == "total" else {"$where": f"calendar_year={k}", "$limit": 500000, "$order": ":id"}
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(H + urllib.parse.urlencode(q), headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
            break
        except Exception as e:
            print("retry", k, e, flush=True)
            time.sleep(10 * (i + 1))
    (RAW / f"{k}.csv").write_bytes(b)
    return k, len(b), b.count(b"\n")


with ThreadPoolExecutor(2) as ex:
    for r in ex.map(one, ["total", 2017, 2018, 2019, 2020, 2026]):
        print(*r, flush=True)
