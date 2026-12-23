"""Round 20: traffic violations of Montgomery County, Maryland, added up on the server. python fetch_CarColours.py RAW_DIR. No single stop, driver or place is downloaded."""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "CarColours"
RAW.mkdir(parents=True, exist_ok=True)
CARS = "vehicle_type in ('02 - Automobile','05 - Light Duty Truck','03 - Station Wagon','04 - Limousine')"
S, N = "count(distinct seq_id) as stops", "count(*) as violations"
Q = {
    "make": (f"color,make,date_extract_y(date_of_stop) as y,{S},{N}", "color,make,y"),
    "time": (f"color,substring(time_of_stop,1,2) as h,date_extract_dow(date_of_stop) as w,{S},{N}", "color,h,w"),
    "type": (f"color,date_extract_y(date_of_stop) as y,violation_type,{S},{N}", "color,y,violation_type"),
    "age": (f"color,year,{S}", "color,year"),
    "charge": (f"color,charge,max(description) as sample,{N}", "color,charge"),
    "total": (f"{S},{N},min(date_of_stop) as first_day,max(date_of_stop) as last_day", None),
}


def one(k):
    sel, grp = Q[k]
    q = {"$select": sel, "$where": CARS, "$limit": 500000, **({"$group": grp} if grp else {})}
    u = "https://data.montgomerycountymd.gov/resource/4mse-ku6q.csv?" + urllib.parse.urlencode(q)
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
