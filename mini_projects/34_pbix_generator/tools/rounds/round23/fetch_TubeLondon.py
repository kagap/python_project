"""Round 23: the London Underground, TfL open data. python fetch_TubeLondon.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(sys.argv[1]) / "TubeLondon"
OUT.mkdir(parents=True, exist_ok=True)
B = "https://s3-eu-west-1.amazonaws.com/crowding.data.tfl.gov.uk/"
files = {f"NBT25{d}.xlsx": f"{B}NUMBAT/NUMBAT 2025/NBT25{d}_Outputs.xlsx" for d in ("MON", "TWT", "FRI", "SAT", "SUN")}
files["boarders.xlsx"] = B + "NUMBAT/NBT16-25_AnnualisedBoarders_Outputs.xlsx"
for y in range(2017, 2026):
    n = f"AnnualisedEntryExit_{y}" if y < 2020 else f"AC{y}_AnnualisedEntryExit" + {2024: "_Public", 2025: "_public"}.get(y, "")
    files[f"ac{y}.xlsx"] = f"{B}Annual Station Counts/{y}/{n}.xlsx"
for x in "bakerloo central district hammersmith-city circle jubilee metropolitan northern piccadilly victoria waterloo-city".split():
    files[f"sp_{x}.json"] = f"https://api.tfl.gov.uk/Line/{x}/StopPoints"
for name, url in files.items():
    if (OUT / name).exists():
        continue
    q = urllib.request.Request(urllib.parse.quote(url, safe=":/"), headers={"User-Agent": "data-portfolio/1.0"})
    (OUT / name).write_bytes(urllib.request.urlopen(q, timeout=120).read())
    time.sleep(0.5)
