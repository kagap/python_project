"""Round 22: speed and red light camera violations in Chicago, added up on the server. python fetch_SpeedCamerasChicago.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "SpeedCamerasChicago"
RAW.mkdir(parents=True, exist_ok=True)
V = "sum(violations) as total,count(*) as rows"
SETS = {"speed": "hhkd-xvj4", "red": "spqx-js37"}
Q = {}
for n, i in SETS.items():
    place = "address" if n == "speed" else "intersection"
    Q |= {f"{n}_day": (i, f"violation_date,{V},count(distinct camera_id) as cameras", "violation_date"),
          f"{n}_month": (i, f"camera_id,date_trunc_ym(violation_date) as month,{V}", "camera_id,month"),
          f"{n}_dow": (i, f"camera_id,date_extract_dow(violation_date) as w,date_extract_y(violation_date) as y,{V}", "camera_id,w,y"),
          f"{n}_place": (i, f"camera_id,{place} as place,address,avg(latitude) as lat,avg(longitude) as lon,min(violation_date) as first_day,max(violation_date) as last_day,max(violations) as highest,{V}", "camera_id,place,address" if n == "red" else "camera_id,address"),
          f"{n}_total": (i, f"{V},min(violation_date) as first_day,max(violation_date) as last_day,count(distinct camera_id) as cameras,max(violations) as highest", None)}
    Q[f"{n}_top"] = (i, f"camera_id,violation_date,address,violations", None)


def one(k):
    i, sel, grp = Q[k]
    q = {"$select": sel, "$limit": 500000, **({"$group": grp} if grp else {})}
    if k.endswith("_top"):
        q |= {"$order": "violations DESC", "$limit": 200}
    u = f"https://data.cityofchicago.org/resource/{i}.csv?" + urllib.parse.urlencode(q)
    for n in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read()
            break
        except Exception as e:
            print("retry", k, e, getattr(e, "read", lambda: b"")()[:300], flush=True)
            time.sleep(5 * (n + 1))
    else:
        return k, "FAILED"
    (RAW / f"{k}.csv").write_bytes(b)
    return k, len(b), b.count(b"\n")


if __name__ == "__main__":
    f = RAW / "areas.csv"          # the outlines of the community areas, GeoJSON
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(urllib.request.Request("https://data.cityofchicago.org/resource/igwz-8jzy.geojson?$limit=100", headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read())
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, [k for k in Q if not (RAW / f"{k}.csv").exists()]):
            print(*r, flush=True)
