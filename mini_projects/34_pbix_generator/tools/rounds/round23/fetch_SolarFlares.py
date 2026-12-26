"""Round 23: solar flares, the science quality flare report of the GOES satellites. python fetch_SolarFlares.py RAW_DIR (one file, 12 MB; its name holds the date of the last flare)."""
import re
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "SolarFlares"
RAW.mkdir(parents=True, exist_ok=True)
BASE = "https://data.ngdc.noaa.gov/platforms/solar-space-observing-satellites/goes/multi/l2/data/xrsf-l2-flrpt_science/csv/"


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300) as r:
        return r.read()


name = re.search(r'href="(sci_xrsf-l2-flrpt_geo_s\d+_e\d+_v[\d-]+\.csv)"', get(BASE).decode()).group(1)
(RAW / "flares.csv").write_bytes(get(BASE + name))
(RAW / "sci_xrsf-l2-flrpt_geo_metadata.json").write_bytes(get(BASE + "sci_xrsf-l2-flrpt_geo_metadata.json"))
print(name, (RAW / "flares.csv").stat().st_size)
