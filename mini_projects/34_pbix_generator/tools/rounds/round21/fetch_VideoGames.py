"""Round 21: video games from Wikidata, by date of publication. python fetch_VideoGames.py RAW_DIR"""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

from wd import ask, names, save, short

RAW = Path(sys.argv[1]) / "VideoGames"
RAW.mkdir(parents=True, exist_ok=True)
D = lambda d: f'"{d}T00:00:00Z"^^xsd:dateTime'
BASE = lambda a, b: f'hint:Query hint:optimizer "None" . {{SELECT DISTINCT ?g {{?g wdt:P31 wd:Q7889; wdt:P577 ?d . FILTER(?d >= {D(a)} && ?d < {D(b)})}}}}'
KIND = {
    "props": (["g", "p", "v"], lambda a, b: f"SELECT DISTINCT ?g ?p ?v {{{BASE(a, b)} VALUES ?p {{wdt:P400 wdt:P136 wdt:P495 wdt:P178 wdt:P179 wdt:P404}} ?g ?p ?v}}"),
    "dates": (["g", "date", "precision", "platform", "rank"], lambda a, b: f"SELECT DISTINCT ?g ?t ?pr ?pl ?r {{{BASE(a, b)} ?g p:P577 ?s . ?s wikibase:rank ?r; psv:P577 ?x . ?x wikibase:timeValue ?t; wikibase:timePrecision ?pr . OPTIONAL {{?s pq:P400 ?pl}}}}"),
    "items": (["g", "links", "en", "mul"], lambda a, b: f"SELECT DISTINCT ?g ?n ?en ?mul {{{BASE(a, b)} ?g wikibase:sitelinks ?n . OPTIONAL {{?g rdfs:label ?en FILTER(LANG(?en) = 'en')}} OPTIONAL {{?g rdfs:label ?mul FILTER(LANG(?mul) = 'mul')}}}}"),
    "steam": (["g", "app"], lambda a, b: f"SELECT DISTINCT ?g ?v {{{BASE(a, b)} ?g wdt:P1733 ?v}}"),
}


def part(k, a, b):
    r = ask(KIND[k][1](a, b))
    if r is None:
        if (b - a).days < 2:
            print("LOST", k, a, b, flush=True)
            return []
        m = a + timedelta(days=(b - a).days // 2)
        return part(k, a, m) + part(k, m, b)
    return r


cuts = [date(1940, 1, 1), date(1980, 1, 1), date(1985, 1, 1)] + [date(y, 1, 1) for y in range(1988, 2014)] + [date(y, m, 1) for y in range(2014, 2027) for m in (1, 4, 7, 10)] + [date(2100, 1, 1)]
have = {k for k in KIND if (RAW / f"{k}.csv").exists()}                               # a second run goes on where the first one stopped
jobs = [(k, a, b) for k in KIND if k not in have for a, b in zip(cuts, cuts[1:])]
rows = {k: [] for k in KIND}
with ThreadPoolExecutor(2) as ex:
    for (k, a, b), r in zip(jobs, ex.map(lambda j: part(*j), jobs)):
        rows[k] += r
        if a.month == 1:
            print(k, a, len(rows[k]), flush=True)
for k in have:
    rows[k] = list(csv.reader(open(RAW / f"{k}.csv", encoding="utf-8")))[1:]
for k, r in rows.items():
    save(RAW / f"{k}.csv", KIND[k][0], r)
ids = {short(r[2]) for r in rows["props"]} | {short(r[3]) for r in rows["dates"] if r[3]}
save(RAW / "names.csv", ["id", "name"], names(i for i in ids if i[:1] == "Q"))
save(RAW / "totals.csv", ["what", "n"], [["all", ask("SELECT (COUNT(*) AS ?n) {?g wdt:P31 wd:Q7889}")[0][0]], ["with a date", ask("SELECT (COUNT(DISTINCT ?g) AS ?n) {?g wdt:P31 wd:Q7889; wdt:P577 ?d}")[0][0]], ["on Steam", ask("SELECT (COUNT(DISTINCT ?g) AS ?n) {?g wdt:P31 wd:Q7889; wdt:P1733 ?d}")[0][0]]])
pl = sorted({short(r[2]) for r in rows["props"] if short(r[1]) == "P400" and short(r[2])[:1] == "Q"})
save(RAW / "launch.csv", ["platform", "date"], ask("SELECT ?p (MIN(?d) AS ?m) {VALUES ?p {" + " ".join("wd:" + x for x in pl) + "} ?p wdt:P577|wdt:P571|wdt:P729 ?d} GROUP BY ?p"))
print("done", flush=True)
