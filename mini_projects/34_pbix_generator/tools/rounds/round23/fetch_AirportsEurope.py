"""Round 23: passengers of the airports of Europe (Eurostat avia_paoa, GISCO airports 2013). python fetch_AirportsEurope.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "AirportsEurope"
RAW.mkdir(parents=True, exist_ok=True)
API = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1"
for name, url in {"full.tsv.gz": f"{API}/data/avia_paoa?format=TSV&compressed=true", "rep.tsv": f"{API}/codelist/ESTAT/REP_AIRP?format=TSV&lang=en",          # a filtered question is queued by the server, the whole table comes at once
                  "Airports-2013-SHP.zip": "https://ec.europa.eu/eurostat/cache/GISCO/geodatafiles/Airports-2013-SHP.zip"}.items():
    b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
    (RAW / name).write_bytes(b)
    print(name, len(b), flush=True)
