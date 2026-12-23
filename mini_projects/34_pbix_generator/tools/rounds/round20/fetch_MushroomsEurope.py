"""Round 20: counts of European mushroom records (Agaricomycetes) from GBIF, only CC0 and CC BY. python fetch_MushroomsEurope.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "data-portfolio/1.0", "Accept": "application/json"}


def jget(url, tries=12):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180))
        except Exception as e:
            if i == tries - 1:
                raise
            print("retry", url[:120], e, flush=True)
            time.sleep(2 * (i + 1))


OUT = Path(sys.argv[1]) / "MushroomsEurope"
OUT.mkdir(parents=True, exist_ok=True)
A = "https://api.gbif.org/v1/"
B = A + "occurrence/search?continent=EUROPE&license=CC0_1_0&license=CC_BY_4_0&year=1990,2026&limit=0"
TOP = 600


def facets(q):
    return {x["field"]: {c["name"]: c["count"] for c in x["counts"]} for x in jget(q)["facets"]}


def save(n, x):
    (OUT / n).write_text(json.dumps(x), encoding="utf-8")


C = B + "&taxonKey=186"
tot = jget(C + "&facet=country&facet=month&facet=year&facet=orderKey&facet=speciesKey&facetLimit=100")
save("total.json", dict(count=tot["count"], facets={x["field"]: {c["name"]: c["count"] for c in x["counts"]} for x in tot["facets"]}))
n_species = 0
for off in range(0, 60000, 1000):                     # how many species have a record at all
    k = len(jget(f"{C}&facet=speciesKey&facetLimit=1000&facetOffset={off}")["facets"][0]["counts"])
    n_species += k
    if k < 1000:
        break
orders = facets(C + "&facet=orderKey&facetLimit=100")["ORDER_KEY"]
info = {k: jget(f"{A}species/{k}")["canonicalName"] for k in orders}
save("orders.json", dict(names=info, counts=orders, n_species=n_species))
countries = facets(C + "&facet=country&facetLimit=100")["COUNTRY"]
save("country_names.json", {c["iso2"]: c["title"] for c in jget(A + "enumeration/country")})
big = [k for k in orders if orders[k] >= 100000][:8]              # the rest = the total less these


def cell(t):
    c, o = t
    return [c, info.get(o, "All"), facets(f"{B}&taxonKey={o}&country={c}&facet=month&facet=year&facetLimit=60")]


with ThreadPoolExecutor(2) as e:
    save("country_order.json", list(e.map(cell, [(c, o) for c in countries for o in big + ["186"]])))
print("country and order done", len(countries), len(big), n_species, flush=True)
keys = list(facets(f"{C}&facet=speciesKey&facetLimit={TOP}")["SPECIES_KEY"].items())


def one(t):
    k, n = t
    s = jget(f"{A}species/{k}")
    v = jget(f"{A}species/{k}/vernacularNames?limit=300")["results"]
    return dict(key=k, n=n, name=s.get("canonicalName"), order=s.get("order"), family=s.get("family"), english=s.get("vernacularName"), names=[x["vernacularName"] for x in v if x.get("language") == "eng"], facets=facets(f"{B}&taxonKey={k}&facet=country&facet=month&facet=year&facetLimit=100"))


with ThreadPoolExecutor(2) as e:
    save("species.json", list(e.map(one, keys)))
print("species done", len(keys), keys[-1], flush=True)
