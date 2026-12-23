"""Round 21: parking citations of Los Angeles, added up on the server (no plates, no VINs, no addresses). python fetch_ParkingTicketsLA.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "ParkingTicketsLA"
RAW.mkdir(parents=True, exist_ok=True)
ALL = "issue_date >= '2014-01-01' and issue_date < '2026-12-01'"
NEW = "issue_date >= '2022-01-01' and issue_date < '2026-12-01'"
MAP = "issue_date >= '2025-01-01' and issue_date < '2026-12-01' and loc_lat between 33.5 and 34.5 and loc_long between -119 and -117.9"
N = "count(*) as n"
Q = {
    "total": (f"{N},sum(fine_amount) as fines,count(fine_amount) as with_fine,min(issue_date) as first,max(issue_date) as last", ALL, None),
    "agency": (f"date_extract_y(issue_date) as y,agency,agency_desc,{N}", ALL, "y,agency,agency_desc"),
    "fine": (f"date_extract_y(issue_date) as y,violation_code,violation_description,fine_amount,{N}", ALL, "y,violation_code,violation_description,fine_amount"),
    "day": (f"issue_date,violation_description,{N},sum(fine_amount) as fines", ALL, "issue_date,violation_description"),
    "time": (f"date_extract_dow(issue_date) as w,issue_time,violation_description,{N}", NEW, "w,issue_time,violation_description"),
    "make": (f"date_extract_y(issue_date) as y,make,color,{N},sum(fine_amount) as fines", NEW, "y,make,color"),
    "makereason": (f"make,violation_description,{N}", NEW, "make,violation_description"),
    "place": (f"round(loc_lat,3) as lat,round(loc_long,3) as lon,violation_description,{N},sum(fine_amount) as fines", MAP, "lat,lon,violation_description"),
}


def one(k):
    f = RAW / f"{k}.csv"
    if f.exists():
        return k, "is there"
    sel, where, grp = Q[k]
    q = {"$select": sel, "$where": where, "$limit": 3000000, **({"$group": grp} if grp else {})}
    u = "https://data.lacity.org/resource/4f5p-udkv.csv?" + urllib.parse.urlencode(q)
    t = time.time()
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=900).read()
            f.write_bytes(b)
            return k, len(b), b.count(b"\n"), round(time.time() - t)
        except Exception as e:
            print("retry", k, e, getattr(e, "read", lambda: b"")()[:200], flush=True)
            time.sleep(15 * (i + 1))
    return k, "FAILED"


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, Q):
        print(*r, flush=True)
