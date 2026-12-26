"""Round 22: waste in Europe, whole tables of Eurostat. python fetch_WasteEurope.py RAW_DIR"""
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "WasteEurope"
RAW.mkdir(parents=True, exist_ok=True)
for c in ("env_wasmun", "env_waspac", "cei_wm011", "cei_wm020", "env_wasfw"):          # municipal waste, packaging, two recycling rates, food waste
    u = f"https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{c}/?format=TSV&compressed=false"
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / f"{c}.tsv").write_bytes(b)
    print(c, len(b), flush=True)
    time.sleep(1)
