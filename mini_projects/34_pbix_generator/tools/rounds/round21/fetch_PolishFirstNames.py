"""Round 21: first names given to children in Poland (dane.gov.pl, dataset 219). python fetch_PolishFirstNames.py RAW_DIR"""
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "PolishFirstNames"
RAW.mkdir(parents=True, exist_ok=True)
# resource of the API: name of the file. pl = Poland by year, w = by voivodeship; f = girls, m = boys
RES = {21457: "pl_2000_2019", 28021: "pl_2020_f", 28020: "pl_2020_m", 36394: "pl_2021_f", 36393: "pl_2021_m", 44824: "pl_2022_f", 44825: "pl_2022_m", 54100: "pl_2023_f", 54099: "pl_2023_m", 63899: "pl_2024_f", 63900: "pl_2024_m",
       1159538: "pl_2025_f", 1159536: "pl_2025_m", 2474883: "half_2026", 69924: "half_2025", 21452: "w_2019_f", 21450: "w_2019_m", 28022: "w_2020_f", 28023: "w_2020_m", 36397: "w_2021_f", 36396: "w_2021_m", 44827: "w_2022_f", 44826: "w_2022_m",
       54102: "w_2023_f", 54101: "w_2023_m", 63901: "w_2024_f", 63902: "w_2024_m", 1159548: "w_2025_f", 1159541: "w_2025_m"}


def get(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
        except Exception as e:
            print("retry", u, e, flush=True)
            time.sleep(5 * (i + 1))
    raise SystemExit("failed " + u)


(RAW / "dataset.json").write_bytes(get("https://api.dane.gov.pl/1.4/datasets/219"))
res = json.loads(get("https://api.dane.gov.pl/1.4/datasets/219/resources?per_page=100"))["data"]
url = {int(r["id"]): (r["attributes"]["file_url"], r["attributes"]["title"]) for r in res}
for i, n in RES.items():
    u, title = url[i]
    b = get(u)
    (RAW / (n + (".csv" if u.lower().endswith("csv") else ".xlsx"))).write_bytes(b)
    print(n, len(b), title, flush=True)
    time.sleep(0.3)
