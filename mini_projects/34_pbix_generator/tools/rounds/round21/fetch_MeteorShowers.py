"""Round 21: all meteor trajectories of 2025 from the Global Meteor Network, one file, packed on the way. python fetch_MeteorShowers.py RAW_DIR"""
import shutil
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "MeteorShowers"
RAW.mkdir(parents=True, exist_ok=True)
U = "https://globalmeteornetwork.org/data/traj_summary_data/traj_summary_yearly_2025.txt"
r = urllib.request.urlopen(urllib.request.Request(U, headers={"User-Agent": "data-portfolio/1.0", "Accept-Encoding": "gzip"}), timeout=300)
print(r.status, r.headers.get("Content-Encoding"), r.headers.get("Last-Modified"))
f = RAW / ("2025.txt.gz" if r.headers.get("Content-Encoding") == "gzip" else "2025.txt")
with open(f, "wb") as o:
    shutil.copyfileobj(r, o, 1 << 20)
print(f, f.stat().st_size)
U = "https://www.ta3.sk/IAUC22DB/MDC2007/Etc/streamfulldata.txt"          # the names of the showers: the list of the IAU Meteor Data Center
b = urllib.request.urlopen(urllib.request.Request(U, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
(RAW / "iau_names.txt").write_bytes(b)
print("names", len(b))
