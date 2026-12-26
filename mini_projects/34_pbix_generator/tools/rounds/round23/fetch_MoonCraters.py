"""Round 23: the craters of the Moon. python fetch_MoonCraters.py RAW_DIR (three files, about 140 MB)."""
import sys
import urllib.request
import zipfile
from pathlib import Path

RAW = Path(sys.argv[1]) / "MoonCraters"
RAW.mkdir(parents=True, exist_ok=True)
FILES = {"robbins.zip": "https://astrogeology.usgs.gov/ckan/dataset/f89f5478-b69a-486c-b9b5-30d7b0c5ad2b/resource/c4f25cc2-4f8a-4207-a845-5e176da3ac5a/download/lunar_crater_database_robbins_2018",
         "names.zip": "https://asc-planetarynames-data.s3.us-west-2.amazonaws.com/MOON_nomenclature_center_pts.zip",
         "lpi.xls": "https://www.lpi.usra.edu/lunar/surface/Lunar_Impact_Crater_Database_v08Sep2015.xls"}
for name, url in FILES.items():
    if not (RAW / name).exists():
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300) as r:
            (RAW / name).write_bytes(r.read())
    if name.endswith(".zip"):
        zipfile.ZipFile(RAW / name).extractall(RAW)
    print(name, (RAW / name).stat().st_size)
