"""Round 23: the time use survey of Eurostat, whole tables as CSV. python fetch_DayInEurope.py RAW_DIR"""
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "DayInEurope"
RAW.mkdir(parents=True, exist_ok=True)


def one(t):
    u = f"https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{t}/?format=SDMX-CSV"
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
    (RAW / f"{t}.csv").write_bytes(b)
    return t, len(b), b.count(b"\n")


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, ["tus_20startime", "tus_20age", "tus_00age"]):
        print(*r, flush=True)
