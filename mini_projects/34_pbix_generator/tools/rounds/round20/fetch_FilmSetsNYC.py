"""Round 20: film permits of New York (NYC Open Data, tg4x-b46p). python fetch_FilmSetsNYC.py RAW_DIR"""
import sys, urllib.parse, urllib.request
from pathlib import Path
out = Path(sys.argv[1]) / "FilmSetsNYC"; out.mkdir(parents=True, exist_ok=True)
u = "https://data.cityofnewyork.us/resource/tg4x-b46p.csv?" + urllib.parse.urlencode({"$limit": 100000, "$order": "eventid"})
(out / "permits.csv").write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read())
