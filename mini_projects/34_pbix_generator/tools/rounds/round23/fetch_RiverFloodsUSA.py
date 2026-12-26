"""Round 23: yearly peaks of American rivers (USGS). The catalogue of gauges by river basin (2,000 square miles and more), then the peaks of the gauges with 80 or more yearly peaks and one since 2023. python fetch_RiverFloodsUSA.py RAW_DIR"""
import io
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

out = Path(sys.argv[1]) / "RiverFloodsUSA"
(out / "cat").mkdir(parents=True, exist_ok=True)
(out / "peaks").mkdir(exist_ok=True)


def get(url, path):
    for i in range(5):
        if path.exists() and path.stat().st_size > 1000:
            return
        try:
            path.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0"}), timeout=280).read())
        except Exception as e:
            print(path.name, e, flush=True)
            time.sleep(6 * (i + 1))


def rdb(path):
    x = pd.read_csv(io.StringIO("\n".join(q for q in path.read_text(encoding="utf-8", errors="replace").splitlines() if not q.startswith("#"))), sep="\t", dtype=str)
    return x.iloc[1:]


CAT = "https://waterservices.usgs.gov/nwis/site/?format=rdb&huc={}&siteType=ST&hasDataTypeCd=pk&seriesCatalogOutput=true&outputDataTypeCd=pk&drainAreaMin=2000"
PEAK = "https://nwis.waterdata.usgs.gov/nwis/peak?multiple_site_no={}&group_key=NONE&format=rdb&date_format=YYYY-MM-DD&rdb_compression=value&list_of_search_criteria=multiple_site_no"
with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda h: get(CAT.format(h), out / "cat" / f"{h}.rdb"), [f"{i:02d}" for i in range(1, 19)]))
c = pd.concat([rdb(f) for f in sorted((out / "cat").glob("*.rdb"))])
c = c[(c.count_nu.astype(int) >= 80) & (c.end_date.str[:4].astype(float) >= 2023)]
ids = sorted(c.site_no.unique())
print(len(ids), "gauges")
parts = [ids[i:i + 60] for i in range(0, len(ids), 60)]
with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda q: get(PEAK.format(",".join(q[1])), out / "peaks" / f"p{q[0]:02d}.rdb"), enumerate(parts)))
