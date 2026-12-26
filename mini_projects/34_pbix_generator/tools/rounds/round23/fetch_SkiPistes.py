"""Round 23: ski areas, pistes and lifts of the world, OpenSkiMap. python fetch_SkiPistes.py RAW_DIR"""
import gzip
import sys
import urllib.request
from pathlib import Path

OUT = Path(sys.argv[1]) / "SkiPistes"
OUT.mkdir(parents=True, exist_ok=True)
for path in ("geojson/ski_areas.geojson", "csv/runs.csv", "csv/lifts.csv"):
    f = OUT / path.split("/")[1]
    if not f.exists():
        r = urllib.request.urlopen(urllib.request.Request("https://tiles.openskimap.org/" + path, headers={"User-Agent": "data-portfolio/1.0", "Accept-Encoding": "gzip"}), timeout=300)
        b = r.read()
        f.write_bytes(gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b)
