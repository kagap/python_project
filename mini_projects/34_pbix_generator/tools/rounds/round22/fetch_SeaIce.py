"""Round 22: the Sea Ice Index (NSIDC G02135, version 4), a few small files. python fetch_SeaIce.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "SeaIce"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://noaadata.apps.nsidc.org/NOAA/G02135/"
F = [f"{p}/daily/data/{p[0].upper()}_seaice_extent_climatology_1981-2010_v4.0.csv" for p in ("north", "south")] + ["north/daily/data/N_seaice_extent_daily_v4.0.csv", "south/daily/data/S_seaice_extent_daily_v4.0.csv", "seaice_analysis/N_Sea_Ice_Index_Regional_Daily_Data_G02135_v4.0.xlsx", "seaice_analysis/S_Sea_Ice_Index_Regional_Daily_Data_G02135_v4.0.xlsx",
     "seaice_analysis/Sea_Ice_Index_Min_Max_Rankings_G02135_v4.0.xlsx", "seaice_analysis/Sea_Ice_Index_Monthly_Data_by_Year_G02135_v4.0.xlsx"]
for f in F:
    b = urllib.request.urlopen(urllib.request.Request(B + f, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / f.split("/")[-1]).write_bytes(b)
    print(f, len(b), flush=True)
