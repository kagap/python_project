"""Round 21: castles, palaces and fortresses from Wikidata, by class. python fetch_Castles.py RAW_DIR"""
import sys
from pathlib import Path

from wd import ask, names, save, short

RAW = Path(sys.argv[1]) / "Castles"
RAW.mkdir(parents=True, exist_ok=True)
tree = []
for r in ("Q23413", "Q16560", "Q1785071", "Q751876"):                        # castle, palace, fort (with fortress), chateau
    a = ask('SELECT ?c ?l (COUNT(?g) AS ?n) {hint:Query hint:optimizer "None" . ?c wdt:P279* wd:' + r + " . ?g wdt:P31 ?c . OPTIONAL {?c rdfs:label ?l FILTER(LANG(?l) = 'en')}} GROUP BY ?c ?l")
    tree += [[r] + x for x in a]
save(RAW / "classes.csv", ["root", "class", "name", "n"], tree)
cl = {short(t[1]): int(t[3]) for t in tree}
print(len(cl), sum(cl.values()), flush=True)
groups, cur = [], []
for c, n in sorted(cl.items(), key=lambda x: -x[1]):
    if n > 3000:
        groups.append([c])
    else:
        cur.append(c)
groups += [cur[i::3] for i in range(3)]
Q = {
    "class": (["g", "class"], "?g ?c", ""),
    "country": (["g", "country"], "?g ?v", "?g wdt:P17 ?v"),
    "coord": (["g", "point"], "?g ?v", "?g wdt:P625 ?v"),
    "built": (["g", "date", "precision", "rank"], "?g ?t ?pr ?r", "?g p:P571 ?s . ?s wikibase:rank ?r; psv:P571 ?x . ?x wikibase:timeValue ?t; wikibase:timePrecision ?pr"),
    "height": (["g", "metres"], "?g ?v", "?g p:P2044/psn:P2044/wikibase:quantityAmount ?v"),
    "state": (["g", "state"], "?g ?v", "?g wdt:P5816 ?v"),
    "style": (["g", "style"], "?g ?v", "?g wdt:P149 ?v"),
    "links": (["g", "links"], "?g ?v", "?g wikibase:sitelinks ?v"),
    "name": (["g", "en", "mul"], "?g ?en ?mul", "OPTIONAL {?g rdfs:label ?en FILTER(LANG(?en) = 'en')} OPTIONAL {?g rdfs:label ?mul FILTER(LANG(?mul) = 'mul')}"),
}


def part(sel, body, cs, tail=""):
    r = ask(f"SELECT DISTINCT {sel} {{VALUES ?c {{{' '.join('wd:' + c for c in cs)}}} ?g wdt:P31 ?c . {tail} {body}}}")
    if r is not None:
        return r
    if len(cs) > 1:
        return part(sel, body, cs[::2]) + part(sel, body, cs[1::2])
    if tail:
        raise SystemExit("too slow: " + body)
    return sum((part(sel, body, cs, f"FILTER(STRENDS(STR(?g), '{i}'))") for i in range(10)), [])      # by the last digit of the id


ids = set()
for k, (head, sel, body) in Q.items():
    rows = sum((part(sel, body, g) for g in groups), [])
    save(RAW / f"{k}.csv", head, rows)
    print(k, len(rows), flush=True)
    if k in ("country", "state", "style"):
        ids |= {short(r[1]) for r in rows}
save(RAW / "names.csv", ["id", "name"], names(i for i in ids if i[:1] == "Q"))
save(RAW / "europe.csv", ["country"], ask("SELECT DISTINCT ?c {?c wdt:P31 wd:Q6256; wdt:P30 wd:Q46}"))
g = [r[0] for r in __import__("csv").reader(open(RAW / "name.csv", encoding="utf-8")) if not r[1] and not r[2]][:]
print("no English name", len(g), flush=True)
save(RAW / "names2.csv", ["id", "name"], names(g))
print("done", flush=True)
