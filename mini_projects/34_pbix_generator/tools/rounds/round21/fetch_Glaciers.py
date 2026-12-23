"""Round 21: the Fluctuations of Glaciers database (one zip of CSV files) and the page with the list of reference glaciers. python fetch_Glaciers.py RAW_DIR"""
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Glaciers"
RAW.mkdir(parents=True, exist_ok=True)
for n, u in (("fog.zip", "https://wgms.ch/downloads/DOI-WGMS-FoG-2026-02-10.zip"), ("ref.html", "https://wgms.ch/products_ref_glaciers/")):
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=500).read()
            break
        except Exception as e:
            print("retry", n, e, flush=True)
            time.sleep(10 * (i + 1))
    (RAW / n).write_bytes(b)
    print(n, len(b))
