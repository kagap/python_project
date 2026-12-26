"""Round 22: dog bites reported in New York City, and the zip code areas with their people. python fetch_DogBitesNYC.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "DogBitesNYC"
RAW.mkdir(parents=True, exist_ok=True)
Q = {"bites.csv": ("rsgh-akpg.csv", {}), "areas.json": ("pri4-ifjk.json", {}), "count.csv": ("rsgh-akpg.csv", {"$select": "count(*)"})}


def one(k):
    u = "https://data.cityofnewyork.us/resource/" + Q[k][0] + "?" + urllib.parse.urlencode({"$limit": 500000, **Q[k][1]})
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read()
            break
        except Exception as e:
            print("retry", k, e, flush=True)
            time.sleep(8 * (i + 1))
    (RAW / k).write_bytes(b)
    return k, len(b), b.count(b"\n")


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, Q):
        print(*r, flush=True)
