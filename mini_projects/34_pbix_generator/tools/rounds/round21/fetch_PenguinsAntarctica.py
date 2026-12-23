"""Round 21: the penguin counts of the Antarctic Penguin Biogeography Project, the Darwin Core archive that GBIF points to. python fetch_PenguinsAntarctica.py RAW_DIR"""
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path

RAW = Path(sys.argv[1]) / "PenguinsAntarctica"
RAW.mkdir(parents=True, exist_ok=True)
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
d = json.loads(get("https://api.gbif.org/v1/dataset/f7c30fac-cf80-471f-8343-4ec5d8594661"))
print(d["license"], d.get("citation", {}).get("text"), d.get("pubDate"), d.get("version"))
(RAW / "dataset.json").write_text(json.dumps(d), encoding="utf-8")
u = [e["url"] for e in d["endpoints"] if e["type"] == "DWC_ARCHIVE"][0]
print(u)
with zipfile.ZipFile(io.BytesIO(get(u))) as z:
    for i in z.infolist():
        if i.filename.rsplit(".", 1)[-1] in ("txt", "xml") and "/" not in i.filename and "\\" not in i.filename:
            (RAW / i.filename).write_bytes(z.read(i))
            print(i.filename, i.file_size)
b = get("https://naciscdn.org/naturalearth/50m/physical/ne_50m_coastline.zip")          # the outline of the continent, public domain
with zipfile.ZipFile(io.BytesIO(b)) as z:
    (RAW / "coast.shp").write_bytes(z.read("ne_50m_coastline.shp"))
print("coast", len(b))
