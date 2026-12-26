"""Round 23: the people of Pantheon, edition 2025. python fetch_FamousPeople.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

f = Path(sys.argv[1]) / "FamousPeople" / "person_2025_update.csv.bz2"
f.parent.mkdir(parents=True, exist_ok=True)
if not f.exists():
    f.write_bytes(urllib.request.urlopen(urllib.request.Request("https://storage.googleapis.com/pantheon-public-data/" + f.name, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read())
print(f.stat().st_size)
