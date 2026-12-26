"""Round 22: the pour points of HydroLAKES version 1.0 (79 MB). python fetch_WorldLakes.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "WorldLakes"
RAW.mkdir(parents=True, exist_ok=True)
u = "https://data.hydrosheds.org/file/hydrolakes/HydroLAKES_points_v10_shp.zip"
b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=500).read()
(RAW / "pts.zip").write_bytes(b)
print(len(b))
