"""Round 22: all adverse event reports for animal medicines, the bulk files of openFDA. python fetch_PetMedicines.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "PetMedicines"
(RAW / "zip").mkdir(parents=True, exist_ok=True)


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
        except Exception as e:
            print("retry", u[-60:], e, flush=True)
            time.sleep(5 * (i + 1))
    raise SystemExit("failed " + u)


(RAW / "download.json").write_bytes(get("https://api.fda.gov/download.json"))
D = json.loads((RAW / "download.json").read_text(encoding="utf-8"))["results"]["animalandveterinary"]["event"]


def one(p):
    f = RAW / "zip" / ("_".join(p["file"].split("/")[-2:]))
    if not f.exists():
        f.write_bytes(get(p["file"]))
    return f.stat().st_size


with ThreadPoolExecutor(3) as ex:
    n = list(ex.map(one, D["partitions"]))
print(D["export_date"], D["total_records"], len(n), sum(n))
