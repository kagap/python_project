"""Round 22: licences of the French sports federations by commune (INJEP, Licence Ouverte). python fetch_FrenchSports.py RAW_DIR"""
import json
import shutil
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "FrenchSports"
RAW.mkdir(parents=True, exist_ok=True)
ask = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120)
SET = "donnees-geocodees-issues-du-recensement-des-licences-et-clubs-aupres-des-federations-sportives-agreees-par-le-ministere-charge-des-sports"
WANT = ["lic-data-2019.csv", "lic-data-2021.csv", "lic-data-2023.csv", "clubs-data-2023.csv", "liste-federations.xlsx", "licences-dictionnaire-des-variables.xlsx"]
res = {r["title"]: r["url"] for r in json.load(ask(f"https://www.data.gouv.fr/api/1/datasets/{SET}/"))["resources"]}
res = {k: res[k] for k in WANT} | {"communes.json": "https://geo.api.gouv.fr/communes?fields=code,nom,centre,population,codeDepartement,codeRegion&format=json"}


def one(k):
    t, f = time.time(), RAW / k
    if not f.exists():
        with ask(res[k]) as r, open(RAW / (k + ".part"), "wb") as o:
            shutil.copyfileobj(r, o, 1 << 20)
        (RAW / (k + ".part")).rename(f)
    return k, f.stat().st_size, round(time.time() - t)


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, res):
        print(*r, "s", flush=True)
