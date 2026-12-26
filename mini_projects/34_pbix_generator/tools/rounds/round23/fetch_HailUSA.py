"""Round 23: hail reports of the USA, one CSV for each period. python fetch_HailUSA.py RAW_DIR"""
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "HailUSA"
RAW.mkdir(parents=True, exist_ok=True)
F = ["55-59", "60-69", "70-79", "80-89", "90-99", "2000-2004", "2005-2007"] + [str(y) for y in range(2008, 2026)]


def one(k):
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(f"https://www.spc.noaa.gov/wcm/data/{k}_hail.csv", headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
            (RAW / f"{k}.csv").write_bytes(b)
            return k, len(b), b.count(b"\n")
        except Exception as e:
            print("retry", k, e, flush=True)
            time.sleep(5 * (i + 1))


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, F):
        print(r, flush=True)
