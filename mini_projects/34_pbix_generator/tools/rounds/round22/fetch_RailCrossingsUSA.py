"""Round 22: accidents at level crossings in the USA (Form 57), added up on the server, and the positions of the crossings (Form 71). python fetch_RailCrossingsUSA.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "RailCrossingsUSA"
RAW.mkdir(parents=True, exist_ok=True)
A, I = "7wn6-i5b9", "m2f8-22s6"
B = "count(*) as n,sum(crossinguserskilled) as k1,sum(employeeskilled) as k2,sum(passengerskilled) as k3,sum(crossingusersinjured) as i1,sum(employeesinjured) as i2,sum(passengersinjured) as i3,sum(totalkilledform57) as k57"          # the total of the form has typing errors in the 1970s (60 for 6), so the parts are used
G = {
    "state": "year,month,statename,publicprivate",
    "clock": "hour,ampm,date_extract_dow(date) as w,visibility,equipmentstruck",
    "road": "year,highwayuser,equipmenttype",
    "action": "year,highwayuseraction,crossingwarningexpanded1",
    "warning": "crossingwarningexpanded1,equipmentstruck,visibility,crossingilluminated",
    "speed": "trainspeed,highwayuser,equipmentstruck",
    "vehicle": "highwayuser,estimatedvehiclespeed,highwayuserposition",
    "weather": "year,weathercondition,visibility,month",
    "crossing": "gradecrossingid",
    "crossing_year": "gradecrossingid,year",
}


def get(name, data, q):
    u = f"https://data.transportation.gov/resource/{data}.csv?" + urllib.parse.urlencode(q)
    t = time.time()
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
            break
        except Exception as e:
            print("retry", name, e, flush=True)
            time.sleep(10 * (i + 1))
    (RAW / f"{name}.csv").write_bytes(b)
    return name, len(b), b.count(b"\n"), round(time.time() - t, 1)


jobs = [(k, A, {"$select": f"{v},{B}", "$group": ",".join(x.split(" as ")[-1] for x in v.split(",")), "$limit": 900000}) for k, v in G.items()]
jobs += [("total", A, {"$select": f"{B},min(date) as first_day,max(date) as last_day"}),
         ("place", I, {"$select": "crossingid,latitude,longitude,statename,cityname,highwayname,crossingposition,crossingclosed,crossingtype,reasondescription", "$limit": 900000})]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(lambda j: get(*j), jobs):
        print(*r, flush=True)
