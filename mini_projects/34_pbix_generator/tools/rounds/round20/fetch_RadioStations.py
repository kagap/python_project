"""Round 20: the station list of Radio Browser. python fetch_RadioStations.py RAW_DIR"""
import json
import sys
import urllib.request
from pathlib import Path

out = Path(sys.argv[1]) / "RadioStations"
out.mkdir(parents=True, exist_ok=True)
for name in ("stations", "stats"):
    rows, step, offset = [], 10000, 0
    while True:
        url = f"https://de1.api.radio-browser.info/json/{name}" + (f"?order=stationuuid&limit={step}&offset={offset}" if name == "stations" else "")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=170) as r:
            part = json.load(r)
        if name == "stats":
            rows = part
            break
        rows += part
        offset += step
        print(len(rows), flush=True)
        if len(part) < step:
            break
    (out / f"{name}.json").write_text(json.dumps(rows), encoding="utf-8")
print("done")
