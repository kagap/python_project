"""Round 23: toilets of Australia in OpenStreetMap (one Overpass query) and the outlines of the states. python fetch_ToiletsAustralia.py RAW_DIR"""
import sys
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

RAW = Path(sys.argv[1]) / "ToiletsAustralia"
(RAW / "ne").mkdir(parents=True, exist_ok=True)
Q = '[out:json][timeout:180];area["ISO3166-1"="AU"][admin_level=2]->.a;nwr["amenity"="toilets"](area.a);out tags center;'


def get(u, data=None):
    return urllib.request.urlopen(urllib.request.Request(u, data, {"User-Agent": "data-portfolio/1.0"}), timeout=300).read()


(RAW / "osm.csv").write_bytes(get("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": Q}).encode()))          # JSON, in spite of the name
(RAW / "ne" / "s.zip").write_bytes(get("https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_1_states_provinces.zip"))
zipfile.ZipFile(RAW / "ne" / "s.zip").extractall(RAW / "ne")
