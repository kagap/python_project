"""Round 22: the lists of space travellers of Jonathan McDowell. python fetch_Astronauts.py RAW_DIR"""
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Astronauts"
RAW.mkdir(parents=True, exist_ok=True)
for n in ("astro", "missions", "rides", "evas"):
    b = urllib.request.urlopen(urllib.request.Request(f"https://planet4589.org/space/astro/tsv/{n}.tsv", headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / f"{n}.tsv").write_bytes(b)
    print(n, len(b), b.count(b"\n"), flush=True)
    time.sleep(1)
