"""Round 23: OSPAR beach litter surveys (ODIMS). python fetch_BeachLitter.py RAW_DIR. One request at a time, 5 seconds apart, as robots.txt asks."""
import io
import re
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

RAW = Path(sys.argv[1]) / "BeachLitter"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://odims.ospar.org"
SUB = [f"ospar_marine_litter_{y}_{n}" for y, k in ((2015, ("03", "04")), (2016, ("03", "06")), (2017, ("03", "04")), *((y, ("01", "02")) for y in range(2018, 2024))) for n in k] + ["ospar_ia2017_beach_litter_2017_02", "ospar_beach_litter_data_snapshot_2022_06", "ospar_beach_litter_survey_sites_2022_06"]


def get(u):
    for i in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=60).read()
            time.sleep(5)
            return b
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(8)


for s in SUB:
    page = (get(f"{B}/en/submissions/{s}/") or b"").decode("utf-8", "replace")
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    print("==", s, " ".join(title[1].split()) if title else "no page", flush=True)
    for h in sorted(set(re.findall(r'href="(/public/submissions/[^"]+)"', page))):
        if not h.endswith(("xlsx", "csv", "zip")) or h.endswith("gis.zip"):
            continue
        f = RAW / h.rsplit("/", 1)[1]
        if not f.exists():
            f.write_bytes(get(B + h))
        print("  ", f.name, f.stat().st_size, flush=True)
        if f.suffix == ".zip":
            z = zipfile.ZipFile(io.BytesIO(f.read_bytes()))
            for n in z.namelist():
                print("     ", n)
                if n.endswith(".csv") and "/" not in n:
                    (RAW / Path(n).name).write_bytes(z.read(n))
