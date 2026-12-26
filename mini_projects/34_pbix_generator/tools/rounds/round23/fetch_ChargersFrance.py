"""Round 23: the consolidated file of public charging points (IRVE) of data.gouv.fr. python fetch_ChargersFrance.py RAW_DIR"""
import json
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "ChargersFrance"
RAW.mkdir(parents=True, exist_ok=True)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=500).read()
d = json.loads(get("https://www.data.gouv.fr/api/1/datasets/5448d3e0c751df01f85d0572/"))
r = next(r for r in d["resources"] if r["format"] == "csv" and "v2.3.1" in r["title"])
b = get(r["url"])
(RAW / "irve.csv").write_bytes(b)
print(d["license"], r["title"], len(b))
