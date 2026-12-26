"""Round 22: passengers of Swiss railway stations. python fetch_SwissStations.py RAW_DIR"""
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "SwissStations"
RAW.mkdir(parents=True, exist_ok=True)
SETS = ["passagierfrequenz", "anzahl-sbb-bahnhofbenutzer", "anzahl-sbb-bahnhofbenutzer-wochentag", "anzahl-sbb-bahnhofbenutzer-tagesverlauf", "haltestelle-uhr"]


def one(k):
    u = f"https://data.sbb.ch/api/explore/v2.1/catalog/datasets/{k}/exports/csv?delimiter=%3B&lang=en"
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / f"{k}.csv").write_bytes(b)
    return k, len(b)


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, SETS):
        print(*r)
