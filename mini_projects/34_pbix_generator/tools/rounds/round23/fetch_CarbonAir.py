"""Round 23: CO2 in the air (NOAA GML) and in ice cores (NOAA NCEI). python fetch_CarbonAir.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "CarbonAir"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://gml.noaa.gov/webdata/ccgg/trends/co2/"
N = "https://www.ncei.noaa.gov/pub/data/paleo/icecore/antarctica/"
U = {f: B + f for f in ("co2_mm_mlo.csv", "co2_annmean_mlo.csv", "co2_gr_mlo.csv", "co2_annmean_gl.csv", "co2_mm_gl.csv", "co2_gr_gl.csv", "co2_daily_mlo.csv")}
U |= {"ice.txt": N + "antarctica2015co2composite.txt", "law.txt": N + "law/law2006.txt", "data.html": "https://gml.noaa.gov/ccgg/trends/data.html"}
for k, u in U.items():
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=180).read()
        (RAW / k).write_bytes(b)
        print(k, len(b), flush=True)
    except Exception as e:
        print("failed", k, e, flush=True)
