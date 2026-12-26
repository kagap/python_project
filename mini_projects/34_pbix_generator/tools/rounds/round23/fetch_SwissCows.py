"""Round 23: cattle of Switzerland. python fetch_SwissCows.py RAW_DIR.
Identitas AG animal statistics (the six cattle files that are still offered), the last public copy of the list of names in the Internet Archive, and the livestock table of the Federal Statistical Office.
All of them are listed on opendata.swiss as "open use, must provide the source"."""
import io
import json
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

OUT = Path(sys.argv[1]) / "SwissCows" / "data"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "data-portfolio/1.0"}


def get(u, body=None):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, data=body, headers=UA | ({"Content-Type": "application/json"} if body else {})), timeout=90).read()
        except Exception as e:
            print(u, e)
            time.sleep(8)
    raise SystemExit("failed " + u)


for f in ("cattle-breeds", "cattle-births", "cattle-CH", "cattle-popVariations", "cattle-usage", "cow-CH"):
    (OUT / f"{f}.csv").write_bytes(get(f"https://www.identitas.ch/images/content/Tierstatistik/{f}.csv"))
for t, f in (("20250313165315", "cattle-topNamesFemale"), ("20240710083613", "cattle-productivelife")):
    (OUT / f"{f}.csv").write_bytes(get(f"https://web.archive.org/web/{t}id_/https://tierstatistik.identitas.ch/data/{f}.csv"))
API = "https://www.pxweb.bfs.admin.ch/api/v1/de/px-x-0702000000_108/px-x-0702000000_108.px"
code = {v["text"]: v["code"] for v in json.loads(get(API))["variables"]}
pick = lambda **k: json.dumps({"query": [{"code": code[a], "selection": {"filter": "item", "values": b}} for a, b in k["q"].items()], "response": {"format": "json-stat2"}}).encode()
base = {"Beobachtungseinheit": ["1", "2", "3", "4", "5", "35"], "Betriebssystem": ["0"], "Betriebsform": ["0"]}
cant = [str(i) for i in range(27)]
(OUT / "canton_year.json").write_bytes(get(API, pick(q=base | {"Kanton": cant, "Landwirtschaftliche Produktionszone": ["0"], "Jahr": [str(i) for i in range(34)]})))
time.sleep(2)
(OUT / "canton_zone.json").write_bytes(get(API, pick(q=base | {"Kanton": cant, "Landwirtschaftliche Produktionszone": ["0", "31", "41", "51", "52", "53", "54", "99"], "Jahr": ["0"]})))
z = zipfile.ZipFile(io.BytesIO(get("https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip")))          # Natural Earth, public domain
for e in ("shp", "dbf"):
    (OUT / f"adm1.{e}").write_bytes(z.read(f"ne_10m_admin_1_states_provinces.{e}"))
print({f.name: f.stat().st_size for f in OUT.iterdir()})
