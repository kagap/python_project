"""Round 23: crocodiles in Queensland. python fetch_CrocodilesQueensland.py RAW_DIR. Queensland Government, CC BY 4.0."""
import json
import sys
import urllib.request
from pathlib import Path

OUT = Path(sys.argv[1]) / "CrocodilesQueensland"
OUT.mkdir(parents=True, exist_ok=True)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
pk = json.loads(get("https://www.data.qld.gov.au/api/3/action/package_show?id=crocodile-sightings-in-queensland"))["result"]
for r in pk["resources"]:
    f = r["url"].rsplit("/", 1)[1]
    try:
        (OUT / f).write_bytes(get(r["url"]))
        print(f, (OUT / f).stat().st_size, r["name"])
    except Exception as e:
        print(f, e)
# the outline of the states, Natural Earth 1:10m, public domain
import io
import zipfile

z = zipfile.ZipFile(io.BytesIO(get("https://naciscdn.org/naturalearth/10m/cultural/ne_10m_admin_1_states_provinces.zip")))
for e in ("shp", "dbf"):
    (OUT / f"adm1.{e}").write_bytes(z.read(f"ne_10m_admin_1_states_provinces.{e}"))
