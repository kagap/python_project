"""Round 23: yearly sea level of the tide gauges of the PSMSL. python fetch_SeaLevel.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "SeaLevel"
RAW.mkdir(parents=True, exist_ok=True)
U = {"land.zip": "https://naciscdn.org/naturalearth/110m/physical/ne_110m_land.zip", "rlr_annual.zip": "https://psmsl.org/data/obtaining/rlr.annual.data/rlr_annual.zip", "list.html": "https://psmsl.org/data/obtaining/", "ref.html": "https://psmsl.org/data/obtaining/reference.php",
     "altimetry.csv": "https://www.star.nesdis.noaa.gov/socd/lsa/SeaLevelRise/slr/slr_sla_gbl_free_ref_90.csv"}
for k, u in U.items():
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=180).read()
        (RAW / k).write_bytes(b)
        print(k, len(b), flush=True)
    except Exception as e:
        print("failed", k, e, flush=True)
