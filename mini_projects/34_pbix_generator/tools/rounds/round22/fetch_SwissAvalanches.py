"""Round 22: avalanche accidents in Switzerland (SLF on EnviDat). python fetch_SwissAvalanches.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "SwissAvalanches"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://www.envidat.ch/dataset/"
FILES = {
    "all.csv": "aa035efb-630a-4b7f-a406-f7a579a74de9/resource/9c1015af-0145-4ee8-968e-075158bc2228/download/avalanche_accidents_all_switzerland_since_1970.csv",
    "all_v2.csv": "aa035efb-630a-4b7f-a406-f7a579a74de9/resource/944beac1-11d1-4c84-9bd9-683d12a3c581/download/version2_avalanche_accidents_all_switzerland_since_1970.csv",
    "fatal.csv": "91c9414e-13ce-49c2-9b1e-3ccc9e4a5314/resource/907dc25c-1e66-4e9c-8c22-050e5b08a917/download/avalanche_accidents_fatal_switzerland_since_1936.csv",
}
for k, u in FILES.items():
    b = urllib.request.urlopen(urllib.request.Request(B + u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / k).write_bytes(b)
    print(k, len(b))
