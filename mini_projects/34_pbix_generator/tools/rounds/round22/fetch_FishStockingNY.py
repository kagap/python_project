"""Round 22: fish stocking lists of New York State. python fetch_FishStockingNY.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "FishStockingNY"
RAW.mkdir(parents=True, exist_ok=True)
for n, u in {"fish.csv": "https://data.ny.gov/resource/e52k-ymww.csv?$limit=500000&$order=:id", "meta.json": "https://data.ny.gov/api/views/e52k-ymww.json", "count.csv": "https://data.ny.gov/resource/e52k-ymww.csv?$select=count(*)"}.items():
    r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300)
    print(n, (RAW / n).write_bytes(r.read()))
