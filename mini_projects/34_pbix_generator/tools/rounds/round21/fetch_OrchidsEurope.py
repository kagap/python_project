"""Round 21: counts of European orchid records (family Orchidaceae) from GBIF, only CC0 and CC BY, only presences. Counts by cells of one degree, never single places. python fetch_OrchidsEurope.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

A = "https://api.gbif.org/v1/"
F = "&license=CC0_1_0&license=CC_BY_4_0&year=1990,2026&continent=EUROPE&occurrenceStatus=PRESENT&limit=0" + "".join("&basisOfRecord=" + b for b in ("HUMAN_OBSERVATION", "OBSERVATION", "PRESERVED_SPECIMEN", "MATERIAL_CITATION", "OCCURRENCE", "MATERIAL_SAMPLE", "MACHINE_OBSERVATION"))
B = A + "occurrence/search?taxonKey={}" + F
FAM = "7689"
SWAPPED = "75956ee6-1a2b-4fa3-b3e8-ccda64ce6c2d"        # a data set with day and month exchanged in many records: it is taken out of the calendar
OUT = Path(sys.argv[1]) / "OrchidsEurope"
OUT.mkdir(parents=True, exist_ok=True)


def jget(url, tries=10):
    time.sleep(0.25)
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "data-portfolio/1.0", "Accept": "application/json"}), timeout=180))
        except Exception as e:
            if i == tries - 1:
                raise
            print("retry", url[-90:], e, flush=True)
            time.sleep(max(10 * (i + 1), int((getattr(e, "headers", None) or {}).get("Retry-After") or 0)))      # the server asks for patience


def facets(taxon, more):
    r = jget(B.format(taxon) + more)
    return dict(count=r["count"], **{x["field"]: {c["name"]: c["count"] for c in x["counts"]} for x in r["facets"]})


def calendar(taxon, more=""):
    """Records by month and by day of the year, without 1 January (the place of dates that name only a year), for all data sets and for the swapped one."""
    q = f"{more}&startDayOfYear=2,366&facet=month&facet=startDayOfYear&facetLimit=366"
    return [facets(taxon, q), facets(taxon, f"{q}&datasetKey={SWAPPED}")]


def save(n, x):
    (OUT / n).write_text(json.dumps(x), encoding="utf-8")


def run(f, items):
    with ThreadPoolExecutor(2) as e:
        return list(e.map(f, items))


def old(n):
    return (OUT / n).exists()


if not old("total.json"):
    t = facets(FAM, "&facet=country&facet=year&facet=genusKey&facet=speciesKey&facet=basisOfRecord&facet=license&facetLimit=2500")
    t["calendar"] = calendar(FAM)
    t["genus_names"] = dict(run(lambda k: (k, jget(f"{A}species/{k}").get("canonicalName", "No name")), list(t["GENUS_KEY"])[:45]))
    t["countries"] = {c["iso2"]: c["title"] for c in jget(A + "enumeration/country")}
    save("total.json", t)
t = json.load(open(OUT / "total.json"))
print(t["count"], len(t["SPECIES_KEY"]), len(t["GENUS_KEY"]), flush=True)
if not old("genus.json"):
    save("genus.json", run(lambda k: [k, facets(k, "&facet=country&facet=year&facetLimit=100"), calendar(k)], list(t["GENUS_KEY"])[:26]))
    print("genera done", flush=True)


def species(k):
    s = jget(f"{A}species/{k}")
    v = jget(f"{A}species/{k}/vernacularNames?limit=300")["results"]
    return dict(key=k, name=s.get("canonicalName"), full=s.get("scientificName"), genus=s.get("genus"), english=s.get("vernacularName"), names=[x["vernacularName"] for x in v if x.get("language") == "eng"], facets=facets(k, "&facet=country&facet=year&facetLimit=100"), calendar=calendar(k))


if not old("species.json"):
    save("species.json", run(species, [k for k, n in t["SPECIES_KEY"].items() if n >= 500]))
    print("species done", flush=True)
BOX = "&hasCoordinate=true&hasGeospatialIssue=false&decimalLatitude={:.5f},{:.5f}&decimalLongitude={:.5f},{:.5f}"
if not old("cells.json"):
    big = [(a, o) for a in range(32, 82, 5) for o in range(-32, 68, 5)]
    n = dict(zip(big, run(lambda q: jget(B.format(FAM) + BOX.format(q[0], q[0] + 5, q[1], q[1] + 5))["count"], big)))
    count = lambda q: jget(B.format(FAM) + BOX.format(q[0], q[0] + 0.99999, q[1], q[1] + 4.99999))["count"]
    strips = [(a + i, o) for (a, o), c in n.items() if 3 <= c < 20000 for i in range(5)]           # in the thin blocks ask for strips first
    good = [q for q, c in zip(strips, run(count, strips)) if c >= 3] + [(a + i, o) for (a, o), c in n.items() if c >= 20000 for i in range(5)]
    small = [(a, o + j) for a, o in good for j in range(5)]
    print("cells to ask", len(small), flush=True)
    part = OUT / "cells_part.jsonl"                     # one line a cell, so that a broken run can go on
    have = {tuple(json.loads(x)[0]) for x in part.read_text().splitlines()} if part.exists() else set()
    f = part.open("a")

    def cell(q):
        f.write(json.dumps([q, facets(FAM, BOX.format(q[0], q[0] + 0.99999, q[1], q[1] + 0.99999) + "&facet=genusKey&facet=speciesKey&facetLimit=600")]) + "\n")
        f.flush()

    run(cell, [q for q in small if q not in have])
    f.close()
    r = [json.loads(x) for x in part.read_text().splitlines()]
    save("cells.json", [x for x in r if x[1]["count"]])
    print("cells done", flush=True)
if not old("bands.json"):
    want = [k for k, n in list(t["SPECIES_KEY"].items())[:14]]
    save("bands.json", run(lambda q: [q[0], q[1], calendar(q[0], f"&hasGeospatialIssue=false&decimalLatitude={q[1]},{q[1] + 3.99999}")], [(k, a) for k in [FAM] + want for a in range(36, 72, 4)]))
print("done")
