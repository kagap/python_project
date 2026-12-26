"""Round 23: the places of the Pleiades gazetteer and the countries of Natural Earth. python fetch_AncientPlaces.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "AncientPlaces"
for name, url in {"places.csv.gz": "https://atlantides.org/downloads/pleiades/dumps/pleiades-places-latest.csv.gz", "ne/ne_50m_admin_0_countries.zip": "https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_0_countries.zip"}.items():
    f = RAW / name
    if f.exists():
        continue
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read())
    print(name, f.stat().st_size)
