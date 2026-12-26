"""Round 22: every master release of Discogs, the monthly dump of 1 December 2026 (CC0). python fetch_MusicStyles.py RAW_DIR"""
import hashlib
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "MusicStyles"
RAW.mkdir(parents=True, exist_ok=True)
U = "https://data.discogs.com/?download=data%2F2026%2Fdiscogs_20261201_"
get = lambda n: urllib.request.urlopen(urllib.request.Request(U + n, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120)
(RAW / "CHECKSUM.txt").write_bytes(get("CHECKSUM.txt").read())
h, n = hashlib.sha256(), 0
with get("masters.xml.gz") as r, open(RAW / "masters.xml.gz", "wb") as f:
    while b := r.read(1 << 20):
        f.write(b)
        h.update(b)
        n += len(b)
print(n, "bytes, checksum fits:", h.hexdigest() in (RAW / "CHECKSUM.txt").read_text())
