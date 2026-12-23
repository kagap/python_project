"""Round 21: the xkcd colour survey: the raw answers and the author's list of 949 colour names. python fetch_ColourNames.py RAW_DIR"""
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "ColourNames"
RAW.mkdir(parents=True, exist_ok=True)
for n, u in (("rgb.txt", "https://xkcd.com/color/rgb.txt"), ("colorsurvey.tar.gz", "https://xkcd.com/color/colorsurvey.tar.gz")):
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=500).read()
            break
        except Exception as e:
            print("retry", n, e, flush=True)
            time.sleep(10 * (i + 1))
    (RAW / n).write_bytes(b)
    print(n, len(b))
with tarfile.open(RAW / "colorsurvey.tar.gz") as t, open(RAW / "mainsurvey_sqldump.txt", "wb") as out:          # only the main survey, as plain bytes
    src = t.extractfile("mainsurvey_sqldump.txt")
    while b := src.read(1 << 22):
        out.write(b)
