"""Round 22: marriages, divorces and births outside marriage from the Eurostat API. python fetch_WeddingsEurope.py RAW_DIR"""
import gzip
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "WeddingsEurope"
RAW.mkdir(parents=True, exist_ok=True)
SETS = "demo_nind demo_ndivind demo_find demo_nsinagec demo_ndivdur".split()


def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0", "Accept-Encoding": "gzip"}), timeout=200)
    b = r.read()
    return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b


def one(d):
    b = get(f"https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{d}?format=TSV")
    (RAW / f"{d}.tsv").write_bytes(b)
    return d, len(b), b.count(b"\n")


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, SETS):
        print(*r, flush=True)
