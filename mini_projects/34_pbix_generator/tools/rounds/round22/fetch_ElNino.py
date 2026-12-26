"""Round 22: the ocean indices of NOAA's Climate Prediction Center, five small text files. python fetch_ElNino.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "ElNino"
RAW.mkdir(parents=True, exist_ok=True)
for name, out in (("oni.ascii.txt", "oni.txt"), ("RONI.ascii.txt", "roni.txt"), ("sstoi.indices", "sstoi.txt"), ("soi", "soi.txt"), ("wksst9120.for", "week.txt")):
    r = urllib.request.Request("https://www.cpc.ncep.noaa.gov/data/indices/" + name, headers={"User-Agent": "data-portfolio/1.0"})
    b = urllib.request.urlopen(r, timeout=90).read()
    (RAW / out).write_bytes(b)
    print(out, len(b), flush=True)
