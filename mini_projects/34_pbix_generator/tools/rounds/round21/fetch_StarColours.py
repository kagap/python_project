"""Round 21: the stars of Wikidata (CC0) that have a number in the Bright Star Catalogue. python fetch_StarColours.py RAW_DIR"""
import csv
import io
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(sys.argv[1]) / "StarColours"
OUT.mkdir(parents=True, exist_ok=True)


def ask(q, tries=8):
    for i in range(tries):
        try:
            r = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q}).encode(), headers={"User-Agent": "data-portfolio/1.0", "Accept": "text/csv"})
            t = urllib.request.urlopen(r, timeout=90).read().decode("utf-8")
            if "TimeoutException" in t:
                raise RuntimeError("timeout in the answer")
            return list(csv.DictReader(io.StringIO(t.replace("http://www.wikidata.org/entity/", ""))))
        except Exception as e:
            print("retry", str(e)[:80], flush=True)
            time.sleep(6 * (i + 1))
    raise SystemExit("gave up")


def save(n, rows):
    with open(OUT / n, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


con = ask('SELECT ?c ?name WHERE { ?c wdt:P31 wd:Q8928 . ?c rdfs:label ?name . FILTER(LANG(?name)="en") }')
save("constellations.csv", con)
print("constellations", len(con), flush=True)


N = [f"HR {i}" for i in range(1, 9111)]              # the numbers of the Bright Star Catalogue: all stars down to about magnitude 6.5
PROPS = "wdt:P31 wdt:P59 wdt:P215 wdt:P1457 wdt:P1458 wdt:P2214 wdt:P6257 wdt:P6258 wdt:P2583"




def props(part):
    v = " ".join(f'"{i}"' for i in part)
    return ask(f"SELECT ?n ?s ?p ?v WHERE {{ VALUES ?n {{ {v} }} ?s wdt:P528 ?n . VALUES ?p {{ {PROPS} }} ?s ?p ?v }}")


def mags(part):
    v = " ".join(f'"{i}"' for i in part)
    return ask(f"SELECT ?n ?s ?m ?band ?rank WHERE {{ VALUES ?n {{ {v} }} ?s wdt:P528 ?n ; p:P1215 ?t . ?t ps:P1215 ?m ; wikibase:rank ?rank . OPTIONAL {{ ?t pq:P1227 ?band }} }}")


def names(part):
    v = " ".join(f'"{i}"' for i in part)
    return ask(f'SELECT ?n ?s ?name WHERE {{ VALUES ?n {{ {v} }} ?s wdt:P528 ?n ; rdfs:label ?name . FILTER(LANG(?name) IN ("en", "mul")) }}')


def errors(part):
    v = " ".join(f'"{i}"' for i in part)
    return ask(f"SELECT ?n ?s ?plx ?up ?rank WHERE {{ VALUES ?n {{ {v} }} ?s wdt:P528 ?n ; p:P2214 ?t . ?t wikibase:rank ?rank ; psv:P2214 ?q . ?q wikibase:quantityAmount ?plx . OPTIONAL {{ ?q wikibase:quantityUpperBound ?up }} }}")


parts = [N[i:i + 200] for i in range(0, len(N), 200)]
with ThreadPoolExecutor(2) as ex:
    for f, n in [q for q in ((props, "props.csv"), (mags, "magnitudes.csv"), (names, "names.csv"), (errors, "parallax.csv")) if not (OUT / q[1]).exists()]:
        rows = [r for q in ex.map(f, parts) for r in q]
        save(n, rows)
        print(n, len(rows), flush=True)
used = {r["v"].rsplit("/", 1)[-1] for r in csv.DictReader(open(OUT / "props.csv", encoding="utf-8")) if r["p"].endswith("/P59")} - {r["c"] for r in con}
if used:                                           # constellations that are filed under another class
    save("constellations.csv", con + ask("SELECT ?c ?name WHERE { VALUES ?c { " + " ".join("wd:" + u for u in used) + ' } ?c rdfs:label ?name . FILTER(LANG(?name) IN ("en", "mul")) }'))
