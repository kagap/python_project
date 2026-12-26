"""Round 22: the Polish register of immovable monuments and the positions of the municipalities. python fetch_MonumentsPoland.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "MonumentsPoland"
RAW.mkdir(parents=True, exist_ok=True)
SPARQL = "https://query.wikidata.org/sparql?format=json&query="
Q = {
    "gmina": "SELECT ?t ?n ?p WHERE { ?g wdt:P1653 ?t; wdt:P625 ?p; rdfs:label ?n. FILTER(LANG(?n)='pl') }",
    "gmina_count": "SELECT (COUNT(*) AS ?c) WHERE { ?g wdt:P1653 ?t; wdt:P625 ?p; rdfs:label ?n. FILTER(LANG(?n)='pl') }",
}


def get(u, to):
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
    to.write_bytes(b)
    print(to.name, len(b), flush=True)


if not (RAW / "reg.zip").exists():
    get("https://api.dane.gov.pl/datasets/1130,rejestr-zabytkow-nieruchomych/resources/files/download", RAW / "reg.zip")
for k, q in Q.items():
    get(SPARQL + urllib.parse.quote(q), RAW / f"{k}.json")
    time.sleep(2)
