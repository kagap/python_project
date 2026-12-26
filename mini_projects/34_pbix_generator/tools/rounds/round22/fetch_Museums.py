"""Round 22: visitors of the museums of France and the list of the museums. python fetch_Museums.py RAW_DIR"""
import json
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "Museums"
RAW.mkdir(parents=True, exist_ok=True)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read()
for slug, name in (("frequentation-des-musees-de-france-1", "page_visitors"), ("musees-de-france-base-museofile", "page_museofile")):
    d = json.loads(get(f"https://www.data.gouv.fr/api/1/datasets/{slug}/"))
    (RAW / f"{name}.json").write_text(json.dumps(d), encoding="utf-8")          # the page with the licence
    for r in d["resources"]:
        if r["format"] in ("csv", "xlsx"):
            b = get(r["url"])
            (RAW / r["url"].split("/")[-1]).write_bytes(b)
            print(d["license"], r["url"].split("/")[-1], len(b))
