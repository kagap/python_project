"""Round 20: the Gazetteer of Planetary Nomenclature, one shapefile for each body. python fetch_PlanetNames.py RAW_DIR"""
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

out = Path(sys.argv[1]) / "PlanetNames"
(out / "zip").mkdir(parents=True, exist_ok=True)


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120) as r:
        return r.read()


page = get("https://planetarynames.wr.usgs.gov/GIS_Downloads")
(out / "gis.html").write_bytes(page)
urls = sorted(set(re.findall(r'https://asc-planetarynames-data[^"]*_center_pts\.zip', page.decode("utf-8"))))


def one(u):
    b = get(u)
    (out / "zip" / u.rsplit("/", 1)[1]).write_bytes(b)
    return len(b)


with ThreadPoolExecutor(6) as ex:
    print(len(urls), sum(ex.map(one, urls)))
