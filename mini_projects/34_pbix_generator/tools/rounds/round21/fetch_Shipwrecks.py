"""Round 21: the Wreck Inventory of Ireland Database, one CSV of the National Monuments Service. python fetch_Shipwrecks.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Shipwrecks"
RAW.mkdir(parents=True, exist_ok=True)
ITEM = "https://www.arcgis.com/sharing/rest/content/items/d4b084c880b546fabe38345461b563d2"
for name, u in (("wrecks.csv", f"{ITEM}/data"), ("item.json", f"{ITEM}?f=json")):
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / name).write_bytes(b)
    print(name, len(b))
