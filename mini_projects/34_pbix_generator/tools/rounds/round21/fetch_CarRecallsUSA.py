"""Round 21: vehicle recalls of the US road safety agency (NHTSA). python fetch_CarRecallsUSA.py RAW_DIR"""
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

out = Path(sys.argv[1]) / "CarRecallsUSA"
out.mkdir(parents=True, exist_ok=True)
D, N = "https://data.transportation.gov/", "https://static.nhtsa.gov/odi/ffdd/rcl/"
U = {"campaigns.csv": D + "resource/6axg-epim.csv?$limit=100000", "view.json": D + "api/views/6axg-epim.json", "RCL.txt": N + "RCL.txt", "post2010.zip": N + "FLAT_RCL_POST_2010.zip", "pre2010.zip": N + "FLAT_RCL_PRE_2010.zip"}


def one(name):
    with urllib.request.urlopen(urllib.request.Request(U[name], headers={"User-Agent": "data-portfolio/1.0"}), timeout=300) as r:
        b = r.read()
    (out / name).write_bytes(b)
    return name, len(b)


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, U):
        print(*r)
