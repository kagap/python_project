"""Round 23: disruptions of Dutch trains (Rijden de Treinen, CC BY 4.0). python fetch_DutchTrains.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "DutchTrains"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://opendata.rijdendetreinen.nl/public"
for name, url in {**{f"disruptions-{y}.csv": f"{B}/disruptions/disruptions-{y}.csv" for y in range(2011, 2026)}, "stations.csv": f"{B}/stations/stations-2023-09.csv"}.items():
    b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / name).write_bytes(b)
    print(name, len(b), flush=True)
