"""Round 23: classified places to stay in France and the centres of the communes. python fetch_HotelsFrance.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "HotelsFrance"
RAW.mkdir(parents=True, exist_ok=True)
GEO = "https://geo.api.gouv.fr/"
URL = {"hebergements_classes.csv": "https://data.classement.atout-france.fr/static/exportHebergementsClasses/hebergements_classes.csv",
       "communes.json": GEO + "communes?fields=nom,code,codesPostaux,centre,codeDepartement,codeRegion,population&format=json",
       "deps.json": GEO + "departements?fields=nom,code,region"}
for name, u in URL.items():
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
    (RAW / name).write_bytes(b)
    print(name, len(b), flush=True)
