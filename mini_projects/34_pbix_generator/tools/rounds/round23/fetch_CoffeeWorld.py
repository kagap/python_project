"""Round 23: coffee in FAOSTAT: three bulk files (370 MB zipped), only the coffee and population rows are kept. python fetch_CoffeeWorld.py RAW_DIR"""
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "CoffeeWorld"
RAW.mkdir(parents=True, exist_ok=True)


def one(f):
    z = RAW / f"{f}.zip"
    if not z.exists():
        r = urllib.request.Request(f"https://bulks-faostat.fao.org/production/{f}_E_All_Data_(Normalized).zip", headers={"User-Agent": "data-portfolio/1.0"})
        with urllib.request.urlopen(r, timeout=300) as i, open(z, "wb") as o:
            while b := i.read(1 << 20):
                o.write(b)
    n = 0
    with zipfile.ZipFile(z) as a, a.open(f"{f}_E_All_Data_(Normalized).csv") as i, open(RAW / f"{f}_coffee.csv", "wb") as o:
        for j, row in enumerate(i):
            if j == 0 or b"offee" in row or (f == "FoodBalanceSheets" and b"opulation" in row):
                o.write(row)
                n += 1
    return f, n


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, ("Production_Crops_Livestock", "Trade_CropsLivestock", "FoodBalanceSheets")):
        print(*r)
