"""Round 22: lists of stadiums, the text of Wikipedia pages (CC BY-SA 4.0), and places from GeoNames (CC BY 4.0). python fetch_Stadiums.py RAW_DIR"""
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Stadiums"
RAW.mkdir(parents=True, exist_ok=True)
LISTS = ["Lists of stadiums", "List of closed stadiums by capacity", "List of future stadiums"] + [f"List of {k} by capacity" for k in (
    "stadiums", "association football stadiums", "indoor arenas", "European stadiums", "Asian stadiums", "African stadiums", "North American stadiums", "South American stadiums", "Oceanian stadiums",
    "cricket grounds", "baseball stadiums", "rugby union stadiums", "rugby league stadiums", "American football stadiums", "tennis stadiums", "motor racing venues")]
q = urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json", "formatversion": 2, "redirects": 1, "titles": "|".join(LISTS)})
G = "https://download.geonames.org/export/dump/"
for name, url in {"lists.json": f"https://en.wikipedia.org/w/api.php?{q}", "cities500.zip": G + "cities500.zip", "countryInfo.txt": G + "countryInfo.txt"}.items():          # one request for all lists
    if not (RAW / name).exists():
        (RAW / name).write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read())
    print(name, (RAW / name).stat().st_size)
