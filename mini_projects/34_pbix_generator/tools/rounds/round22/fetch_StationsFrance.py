"""Round 22: French stations: passengers, places and cleaning checks (open data of SNCF). python fetch_StationsFrance.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "StationsFrance"
RAW.mkdir(parents=True, exist_ok=True)
BASE = "https://ressources.data.sncf.com/api/explore/v2.1/catalog/datasets/"


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=180).read()
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(10 * (i + 1))
    raise SystemExit("failed: " + u)


for n in ("frequentation-gares-archive", "frequentation-gares", "gares-de-voyageurs", "liste-des-gares", "proprete-en-gare"):
    meta = get(BASE + n)
    (RAW / f"{n}.json").write_bytes(meta)
    b = get(BASE + n + "/exports/csv?delimiter=%3B&use_labels=false")
    (RAW / f"{n}.csv").write_bytes(b)
    m = json.loads(meta)["metas"]["default"]
    print(n, len(b), b.count(b"\n"), m["records_count"], m["license"], flush=True)
