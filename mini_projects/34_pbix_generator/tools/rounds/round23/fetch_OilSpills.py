"""Round 23: NOAA IncidentNews, one CSV with every incident. python fetch_OilSpills.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

out = Path(sys.argv[1]) / "OilSpills"
out.mkdir(parents=True, exist_ok=True)
if not (out / "incidents.csv").exists():
    r = urllib.request.Request("https://incidentnews.noaa.gov/raw/incidents.csv", headers={"User-Agent": "data-portfolio/1.0"})
    (out / "incidents.csv").write_bytes(urllib.request.urlopen(r, timeout=120).read())
