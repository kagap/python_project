"""Round 18: download the raw files. python fetch.py RAW_DIR [name ...]"""
import gzip
import json
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1])
UA = {"User-Agent": "Mozilla/5.0 (data portfolio script)"}


def get(url, tries=4, timeout=120):
    for i in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
            return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def save(url, name):
    f = RAW / name
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        t = f.with_suffix(f.suffix + ".part")
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r, open(t, "wb") as o:
            shutil.copyfileobj(r, o, 1 << 20)
        t.rename(f)
    return f"{name} {f.stat().st_size / 1e6:.1f} MB"


def surnames():
    r = json.loads(get("https://api.dane.gov.pl/1.4/datasets/1681/resources?per_page=100&sort=-data_date"))["data"]
    out = []
    for x in r:
        a = x["attributes"]
        if "2026-01-20" in a["title"]:
            u = a.get("file_url") or a.get("download_url") or a.get("link")
            out.append(save(u, f"surnames/{x['id']}_{'m' if 'męskie' in a['title'] else 'f'}{'_voiv' if 'wojew' in a['title'] else ''}.xlsx"))
    return out


def cars():
    page = get("https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files").decode()
    return save(re.search(r'https://assets[^"\\]*df_VEH0120_GB\.csv', page).group(0), "cars/veh0120.csv")


def lifting():
    return save("https://openpowerlifting.gitlab.io/opl-csv/files/openpowerlifting-latest.zip", "lifting/opl.zip")


def wikidata(kind, extra):
    q = f"SELECT ?x ?xLabel ?c ?country ?countryLabel {extra[0]} WHERE {{ ?x wdt:P31 wd:{kind}; wdt:P625 ?c. OPTIONAL {{ ?x wdt:P17 ?country }} {extra[1]} SERVICE wikibase:label {{ bd:serviceParam wikibase:language 'en,mul,pl,de,fr,es,nl,sv,nb,fi,it' }} }}"
    return "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(q)


def towers():
    """Skyscrapers: height, floors, year, city. (The shipwrecks of Wikidata were tried first: nearly all British, without years or depths.)"""
    return save(wikidata("Q11303", ("?built ?opened ?height ?floors ?cityLabel ?use ?useLabel ?archLabel ?gone", "OPTIONAL { ?x wdt:P571 ?built } OPTIONAL { ?x wdt:P1619 ?opened } OPTIONAL { ?x wdt:P2048 ?height } OPTIONAL { ?x wdt:P1101 ?floors } OPTIONAL { ?x wdt:P131 ?city } OPTIONAL { ?x wdt:P366 ?use } OPTIONAL { ?x wdt:P84 ?arch } OPTIONAL { ?x wdt:P576 ?gone }")), "towers/towers.json")


def lights():
    return save(wikidata("Q39715", ("?built ?opened ?height ?focal ?range", "OPTIONAL { ?x wdt:P571 ?built } OPTIONAL { ?x wdt:P1619 ?opened } OPTIONAL { ?x wdt:P2048 ?height } OPTIONAL { ?x wdt:P2923 ?focal } OPTIONAL { ?x wdt:P2929 ?range }")), "lights/lights.json")


def waves():
    for kind in ("tsunamis/events", "volcanoes"):
        items, page, total = [], 1, 1
        while page <= total:
            d = json.loads(get(f"https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/{kind}?itemsPerPage=200&page={page}"))
            items += d["items"]
            total, page = d["totalPages"], page + 1
        f = RAW / f"waves/{kind.split('/')[0]}.json"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(items), encoding="utf-8")
        print("waves", kind, len(items), "of", d["totalItems"])
    return "waves"


def fireballs():
    return save("https://ssd-api.jpl.nasa.gov/fireball.api", "fireballs/fireballs.json")


def films():
    return save("https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/lieux-de-tournage-a-paris/exports/json", "films/films.json")


def melbourne():
    h = "https://data.melbourne.vic.gov.au/api/explore/v2.1/catalog/datasets/"
    return save(h + "pedestrian-counting-system-monthly-counts-per-hour/exports/csv?delimiter=%2C", "melbourne/counts.csv"), save(h + "pedestrian-counting-system-sensor-locations/exports/csv?delimiter=%2C", "melbourne/sensors.csv")


def seattle():
    """Sums made by the server: checkouts by month and kind of material, and the most borrowed titles of every year."""
    base = "https://data.seattle.gov/resource/tmmm-ytt6.json?"
    q = lambda **k: json.loads(get(base + urllib.parse.urlencode({"$" + a: b for a, b in k.items()}), timeout=300))
    d = RAW / "seattle"
    d.mkdir(parents=True, exist_ok=True)

    def year(y):
        f = d / f"{y}.json"
        if not f.exists():
            m = q(select="checkoutyear,checkoutmonth,usageclass,materialtype,sum(checkouts) as n,count(*) as titles", where=f"checkoutyear={y}", group="checkoutyear,checkoutmonth,usageclass,materialtype", limit=5000)
            t = q(select="title,creator,materialtype,usageclass,sum(checkouts) as n", where=f"checkoutyear={y}", group="title,creator,materialtype,usageclass", order="n desc", limit=1500)
            f.write_text(json.dumps({"months": m, "titles": t}), encoding="utf-8")
        return y

    with ThreadPoolExecutor(3) as ex:
        return list(ex.map(year, range(2005, 2027)))


def austin():
    return [save(f"https://data.austintexas.gov/resource/{i}.csv?$limit=1000000".replace("$", "%24"), f"austin/{n}.csv") for i, n in (("wter-evkm", "intakes"), ("9t4d-g238", "outcomes"))]


def hygiene():
    page = get("https://ratings.food.gov.uk/open-data").decode("utf-8", "ignore")
    urls = ["https://ratings.food.gov.uk" + u for u in sorted(set(re.findall(r"/api/open-data-files/FHRS\d+en-GB\.xml", page)))]          # FHRS: England, Wales, Northern Ireland; Scotland has another scheme
    with ThreadPoolExecutor(4) as ex:
        return len(list(ex.map(lambda u: save(u, "hygiene/" + u.rsplit("/", 1)[1]), urls)))


if __name__ == "__main__":
    ALL = [surnames, cars, lifting, towers, lights, waves, fireballs, films, melbourne, seattle, austin, hygiene]

    def run(f):
        try:
            return f.__name__, f()
        except Exception as e:
            return f.__name__, "FAILED", repr(e)[:300]

    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(run, [f for f in ALL if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]]):
            print(*r, flush=True)
