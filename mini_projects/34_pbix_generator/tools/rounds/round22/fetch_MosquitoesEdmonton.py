"""Round 22: the mosquito traps of the city of Edmonton and the weather of the same portal. python fetch_MosquitoesEdmonton.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "MosquitoesEdmonton"
RAW.mkdir(parents=True, exist_ok=True)
Q = {"traps.csv": ("dg7f-ubac.csv", {}), "co2.csv": ("uezh-cisn.csv", {}), "count.csv": ("dg7f-ubac.csv", {"$select": "count(*),sum(count)"}), "places.csv": ("rh82-ntt9.csv", {}), "weather.csv": ("s4ws-tdws.csv", {"$where": "date >= '1990-01-01T00:00:00'"})}


def one(k):
    u = "https://data.edmonton.ca/resource/" + Q[k][0] + "?" + urllib.parse.urlencode({"$limit": 500000, **Q[k][1]})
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
