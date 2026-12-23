"""Round 20: NYC Ferry boardings, added up on the server. python fetch_FerriesNYC.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "FerriesNYC"
RAW.mkdir(parents=True, exist_ok=True)
B = "sum(boardings) as boardings,count(*) as rows"
Q = {
    "day": (f"date,route,typeday,{B}", "date,route,typeday"),
    "hour": (f"route,hour,date_extract_dow(date) as w,date_extract_y(date) as y,{B}", "route,hour,w,y"),
    "stop": (f"route,stop,direction,date_extract_y(date) as y,{B}", "route,stop,direction,y"),
    "stophour": (f"stop,hour,typeday,date_extract_y(date) as y,{B}", "stop,hour,typeday,y"),
    "total": (f"{B},min(date) as first_day,max(date) as last_day", None),
}


def one(k):
    sel, grp = Q[k]
    q = {"$select": sel, "$limit": 500000, **({"$group": grp} if grp else {})}
    u = "https://data.cityofnewyork.us/resource/t5n6-gx8c.csv?" + urllib.parse.urlencode(q)
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
            break
        except Exception as e:
            print("retry", k, e, flush=True)
            time.sleep(10 * (i + 1))
    (RAW / f"{k}.csv").write_bytes(b)
    return k, len(b), b.count(b"\n")


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, Q):
        print(*r, flush=True)
