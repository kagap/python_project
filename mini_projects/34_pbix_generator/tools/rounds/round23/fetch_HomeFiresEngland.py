"""Round 23: fires in homes in England, one row a fire (three ODS files). python fetch_HomeFiresEngland.py RAW_DIR"""
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "HomeFiresEngland"
RAW.mkdir(parents=True, exist_ok=True)


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=600).read()


page = json.dumps(json.loads(get("https://www.gov.uk/api/content/government/statistics/fire-statistics-incident-level-datasets")))
links = sorted(set(re.findall(r"https://assets[^\"\\ ]+/Dwelling_fires_dataset_[^\"\\ ]+\.ods", page)))


def one(u):
    f = RAW / u.rsplit("/", 1)[1]
    f.write_bytes(get(u))
    return f.name, f.stat().st_size


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, links):
        print(*r, flush=True)
