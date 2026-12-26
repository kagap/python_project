"""Round 22: mountains with a height from Wikidata, the long lists asked through the open QLever copy, which has a budget of query time for each hour. python fetch_WorldMountains.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "WorldMountains"
RAW.mkdir(parents=True, exist_ok=True)
PX = """PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX p: <http://www.wikidata.org/prop/> PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX ps: <http://www.wikidata.org/prop/statement/> PREFIX psn: <http://www.wikidata.org/prop/statement/value-normalized/> PREFIX psv: <http://www.wikidata.org/prop/statement/value/> PREFIX pqv: <http://www.wikidata.org/prop/qualifier/value/>
PREFIX wikibase: <http://wikiba.se/ontology#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> """
# mountain, summit, volcano, stratovolcano, shield volcano, central, active and extinct volcano, caldera, massif
KIND = "VALUES ?t {wd:Q8502 wd:Q207326 wd:Q8072 wd:Q169358 wd:Q190869 wd:Q1330974 wd:Q159954 wd:Q1197120 wd:Q1061151} ?m wdt:P31 ?t . "
norm = lambda q: f"?m p:{q} ?s . ?s a wikibase:BestRank ; psn:{q}/wikibase:quantityAmount ?v . "
Q = {
    "height": f"SELECT ?m ?t ?v WHERE {{ {KIND}{norm('P2044')} }}",
    "place": f"SELECT DISTINCT ?m ?xy WHERE {{ {KIND}?m wdt:P625 ?xy }}",
    "country": f"SELECT DISTINCT ?m ?c WHERE {{ {KIND}?m wdt:P17 ?c }}",
    "prominence": f"SELECT DISTINCT ?m ?v WHERE {{ {KIND}{norm('P2660')} }}",
    "isolation": f"SELECT DISTINCT ?m ?v WHERE {{ {KIND}{norm('P2659')} }}",
    "range": f"SELECT DISTINCT ?m ?r ?rl WHERE {{ {KIND}?m wdt:P4552 ?r . ?r rdfs:label ?rl . FILTER(LANG(?rl) = \"en\") }}",
    "label": f"SELECT DISTINCT ?m ?l WHERE {{ {KIND}?m rdfs:label ?l . FILTER(LANG(?l) = \"en\" || LANG(?l) = \"mul\") }}",
    "links": f"SELECT DISTINCT ?m ?n WHERE {{ {KIND}?m wikibase:sitelinks ?n }}",
    "ascent": f"SELECT DISTINCT ?m ?d ?pr WHERE {{ {KIND}?m p:P793 ?s . ?s ps:P793 wd:Q1194369 ; pqv:P585 ?x . ?x wikibase:timeValue ?d ; wikibase:timePrecision ?pr }}",
    "roofs": "SELECT DISTINCT ?c ?cl ?m ?l ?v WHERE { ?c wdt:P31 wd:Q3624078 ; rdfs:label ?cl ; p:P610 ?q . ?q a wikibase:BestRank ; ps:P610 ?m . ?m rdfs:label ?l ; p:P2044 ?s . ?s a wikibase:BestRank ; psn:P2044/wikibase:quantityAmount ?v . FILTER(LANG(?cl) = \"en\" && LANG(?l) = \"en\") }",
    "countries": "SELECT DISTINCT ?c ?cl ?kk WHERE { ?c wdt:P297 ?iso ; wdt:P30 ?kk ; rdfs:label ?cl . FILTER(LANG(?cl) = \"en\") }",
}
SMALL = ("roofs", "countries")          # these go to the query service of Wikidata itself
for k in sys.argv[2:] or Q:
    q = Q[k]
    for i in range(4):
        try:
            r = urllib.request.Request(("https://query.wikidata.org/sparql?" if k in SMALL else "https://qlever.dev/api/wikidata?") + urllib.parse.urlencode({"query": PX + q}), headers={"User-Agent": "data-portfolio/1.0", "Accept": "text/csv"})
            b = urllib.request.urlopen(r, timeout=120).read()
            break
        except Exception as e:
            b = b""
            print("retry", k, e, getattr(e, "read", lambda: b"")()[:300], flush=True)
            time.sleep(32)
    if not b:
        raise SystemExit(f"{k}: no answer")
    (RAW / f"{k}.csv").write_bytes(b)
    print(k, len(b), b.count(b"\n"), flush=True)
    time.sleep(1)
