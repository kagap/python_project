"""Round 21: a gentle client of the Wikidata query service, for fetch_VideoGames.py and fetch_Castles.py."""
import csv
import io
import time
import urllib.error
import urllib.parse
import urllib.request


def ask(q, tries=7):
    """The rows of a query as lists, or None when the server has no time for it."""
    for i in range(tries):
        try:
            start = time.time()
            r = urllib.request.Request("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": q}).encode(), {"User-Agent": "data-portfolio/1.0", "Accept": "text/csv"})
            t = urllib.request.urlopen(r, timeout=100).read().decode("utf-8")
            if "TimeoutException" in t[-4000:] or time.time() - start > 55:          # at 60 s the server cuts the answer without a word
                return None
            rows = list(csv.reader(io.StringIO(t)))
            if not t.endswith("\n") or len(rows[-1]) != len(rows[0]):                                # cut in the middle of a row
                return None
            return rows[1:]
        except urllib.error.HTTPError as e:
            if e.code == 500 or (e.code in (502, 504) and i >= 2):
                return None
            time.sleep(int(e.headers.get("Retry-After") or 0) or 8 * (i + 1))
        except Exception:
            time.sleep(8 * (i + 1))
    raise SystemExit("no answer: " + q[:200])


short = lambda s: s.replace("http://www.wikidata.org/entity/", "").replace("http://www.wikidata.org/prop/direct/", "")


def save(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([short(c) for c in r] for r in rows)


def names(ids, extra=""):
    """English names (or the name for all languages, or another one) of the items."""
    out, ids = [], sorted(ids)
    for i in range(0, len(ids), 700):
        v = " ".join("wd:" + x for x in ids[i:i + 700])
        out += ask('SELECT ?i ?iLabel {VALUES ?i {' + v + '} SERVICE wikibase:label {bd:serviceParam wikibase:language "en,mul,de,fr,es,it,pl,pt,nl,cs,ja"}}') or []
    return out
