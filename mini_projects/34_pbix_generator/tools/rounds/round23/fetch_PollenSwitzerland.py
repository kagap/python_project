"""Round 23: daily and yearly pollen counts of the MeteoSwiss stations. python fetch_PollenSwitzerland.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "PollenSwitzerland"
RAW.mkdir(parents=True, exist_ok=True)
API = "https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-pollen"


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(5 * (i + 1))


urls = [a["href"] for a in json.loads(get(API))["assets"].values()]
page = json.loads(get(API + "/items?limit=100"))
for it in page["features"]:
    urls += [a["href"] for n, a in it["assets"].items() if "_h_" not in n]


def one(u):
    b = get(u)
    (RAW / u.rsplit("/", 1)[1]).write_bytes(b)
    return u.rsplit("/", 1)[1], len(b)


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, urls):
        print(*r, flush=True)
