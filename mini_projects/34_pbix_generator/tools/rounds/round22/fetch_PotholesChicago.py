"""Round 22: potholes patched in Chicago, with the daily weather at O'Hare. python fetch_PotholesChicago.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "PotholesChicago"
RAW.mkdir(parents=True, exist_ok=True)
C = "https://data.cityofchicago.org/resource/"
Q = {"patched": C + "wqdh-9gek.csv?" + urllib.parse.urlencode({"$select": "address,request_date,completion_date,number_of_potholes_filled_on_block as patched,latitude,longitude", "$limit": 1000000, "$order": ":id"}),
     "total": C + "wqdh-9gek.csv?" + urllib.parse.urlencode({"$select": "count(*) as rows,sum(number_of_potholes_filled_on_block) as potholes,min(completion_date) as a,max(completion_date) as b"}),
     "areas": C + "igwz-8jzy.geojson?$limit=100",
     "weather": "https://www.ncei.noaa.gov/access/services/data/v1?" + urllib.parse.urlencode({"dataset": "daily-summaries", "stations": "USW00094846", "startDate": "2010-01-01", "endDate": "2026-12-23", "dataTypes": "TMAX,TMIN,SNOW,PRCP", "units": "metric", "format": "csv"})}
for k, u in Q.items():
    if (RAW / f"{k}.csv").exists():
        continue
    for n in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read()
            (RAW / f"{k}.csv").write_bytes(b)
            print(k, len(b), b.count(b"\n"), flush=True)
            break
        except Exception as e:
            print("retry", k, e, getattr(e, "read", lambda: b"")()[:300], flush=True)
            time.sleep(5 * (n + 1))
