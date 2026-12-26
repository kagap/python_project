"""Round 23: the weather of Curiosity, sol by sol (REMS, Centro de Astrobiologia, served by NASA). python fetch_MarsWeather.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "MarsWeather"
RAW.mkdir(parents=True, exist_ok=True)
b = urllib.request.urlopen(urllib.request.Request("https://mars.nasa.gov/rss/api/?feed=weather&category=msl&feedtype=json", headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
(RAW / "msl.json").write_bytes(b)
print(len(b))
