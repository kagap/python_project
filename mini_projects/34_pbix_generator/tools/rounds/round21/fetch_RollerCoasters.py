"""Round 21: roller coasters and amusement parks in Wikidata. python fetch_RollerCoasters.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "RollerCoasters"
RAW.mkdir(parents=True, exist_ok=True)
LAB = 'SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mul,de,fr,es,nl,it,pl,sv,da,ja,zh". }'
CLASS = {"coasters": "Q204832", "parks": "Q194195"}


def ask(q):
    for t in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers={"User-Agent": "data-portfolio/1.0", "Accept": "text/csv"}), timeout=90).read().decode("utf-8")
        except OSError as e:
            print("retry", q[:90], e, flush=True)
            time.sleep(10 * (t + 1))
    raise SystemExit("failed " + q[:300])


def linked(ps):
    return f"SELECT DISTINCT ?i ?p ?v ?vLabel WHERE {{ #ITEMS VALUES ?p {{ {' '.join('wdt:' + p for p in ps)} }} ?i ?p ?v . {LAB} }}"


def dates(ps):
    return "SELECT ?i ?p ?v ?prec WHERE { " + " UNION ".join(f'{{ #ITEMS ?i p:{p} ?s . ?s a wikibase:BestRank ; psv:{p} ?n . ?n wikibase:timeValue ?v ; wikibase:timePrecision ?prec . BIND("{p}" AS ?p) }}' for p in ps) + " }"


def amounts(ps):
    return "SELECT ?i ?p ?a ?u ?uLabel ?rank ?part ?partLabel WHERE { " + " UNION ".join(f'{{ #ITEMS ?i p:{p} ?s . ?s psv:{p} ?n ; wikibase:rank ?rank . ?n wikibase:quantityAmount ?a ; wikibase:quantityUnit ?u . OPTIONAL {{ ?s pq:P518 ?part }} BIND("{p}" AS ?p) }}' for p in ps) + f" {LAB} }}"


ITEMS = f"SELECT DISTINCT ?i ?iLabel ?links WHERE {{ #ITEMS ?i wikibase:sitelinks ?links . {LAB} }}"
PLACE = "SELECT ?i ?v WHERE { #ITEMS ?i wdt:P625 ?v }"
Q = {"coasters": [("names", ITEMS), ("linked", linked("P31 P17 P176 P186 P276 P361 P131 P5817 P287".split())), ("dates", dates("P1619 P571 P580 P729 P3999 P582 P576 P730".split())), ("amounts", amounts("P2043 P2048 P2052 P2047 P2130".split())), ("places", PLACE), ("rcdb", PLACE.replace("P625", "P2751"))],
     "parks": [("names", ITEMS), ("linked", linked("P31 P17 P127 P137".split())), ("dates", dates("P1619 P571 P580 P3999 P582 P576".split())), ("places", PLACE), ("visitors", "SELECT ?i ?a ?when WHERE { #ITEMS ?i p:P1174 ?s . ?s ps:P1174 ?a . OPTIONAL { ?s pq:P585 ?when } }")]}
for what, qs in Q.items():
    f = RAW / f"{what}_ids.csv"
    if not f.exists():
        f.write_text(ask(f"SELECT DISTINCT ?i WHERE {{ ?i wdt:P31/wdt:P279* wd:{CLASS[what]} }}"), encoding="utf-8")
    ids = [x.strip().rsplit("/", 1)[1] for x in f.read_text(encoding="utf-8").splitlines()[1:] if x.strip()]
    print(what, len(ids), flush=True)
    for k, q in qs:
        g = RAW / f"{what}_{k}.csv"
        if g.exists():
            continue
        out = []
        for j in range(0, len(ids), 400):                       # in blocks of 400 items, which the server answers fast
            r = ask(q.replace("#ITEMS", "VALUES ?i { " + " ".join("wd:" + x for x in ids[j:j + 400]) + " }")).splitlines(True)
            out += r if not out else r[1:]
            time.sleep(0.5)
        g.write_text("".join(out), encoding="utf-8", newline="")
        print(what, k, len(out), flush=True)
