"""Round 19: download the sources. python fetch.py RAW_DIR name ... Every source gets its own folder. Read what you downloaded with python -I."""
import csv
import gzip
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1])
UA = {"User-Agent": "data-portfolio/1.0"}


def get(url, tries=4, post=None, timeout=180):
    for i in range(tries):
        try:
            h = dict(UA, **({"Content-Type": "application/json"} if post else {}))
            return urllib.request.urlopen(urllib.request.Request(url, headers=h, data=json.dumps(post).encode() if post else None), timeout=timeout)
        except Exception as e:
            if i == tries - 1:
                raise
            print("retry", url[:90], e, flush=True)
            time.sleep(15 * (i + 1))


def save(name, file, url, **k):
    p = RAW / name
    p.mkdir(parents=True, exist_ok=True)
    with get(url, **k) as r, open(p / file, "wb") as f:
        while b := r.read(1 << 20):
            f.write(b)
    print(name, file, round((p / file).stat().st_size / 1e6, 2), "MB", flush=True)


def soda(host, ident, **q):
    return f"https://{host}/resource/{ident}.csv?" + urllib.parse.urlencode({"$" + k: v for k, v in q.items()})


def art():
    """Every work with a measured colour, page by page: the API allows 10,000 results a query, so the ids are cut into slices, and 60 calls a minute."""
    F = "id,title,artist_title,date_start,date_end,place_of_origin,department_title,artwork_type_title,classification_title,style_title,color,colorfulness"
    out = RAW / "art"
    out.mkdir(parents=True, exist_ok=True)
    rows, last = [], 0
    while True:
        q = {"fields": F, "limit": 100, "sort": [{"id": "asc"}], "query": {"bool": {"must": [{"exists": {"field": "color"}}, {"range": {"id": {"gt": last}}}]}}}
        t = time.time()
        d = json.load(get("https://api.artic.edu/api/v1/artworks/search", post=q))["data"]
        if not d:
            break
        rows += d
        last = d[-1]["id"]
        if len(rows) % 10000 == 0:
            print("art", len(rows), last, flush=True)
        time.sleep(max(0, 1.02 - (time.time() - t)))
    (out / "art.json").write_text(json.dumps(rows), encoding="utf-8")
    print("art done", len(rows), flush=True)


def dinosaurs():
    save("dinosaurs", "occ.csv", "https://paleobiodb.org/data1.2/occs/list.csv?base_name=Dinosauria&show=coords,class,classext,time,loc,ident&limit=all")
    for g in ("Theropoda", "Sauropodomorpha", "Ornithopoda", "Ceratopsia", "Thyreophora", "Pachycephalosauria", "Avialae"):
        save("dinosaurs", g + ".csv", f"https://paleobiodb.org/data1.2/occs/list.csv?base_name={g}&limit=all")


def countries():
    save("countries", "countries.json", "https://api.gbif.org/v1/enumeration/country")


def aurora():
    save("aurora", "kp.txt", "https://kp.gfz.de/app/files/Kp_ap_since_1932.txt")


def squirrels():
    save("squirrels", "squirrels.csv", soda("data.cityofnewyork.us", "vfnx-vebw", limit=5000))


def lotto():
    save("lotto", "powerball.csv", soda("data.ny.gov", "d6yy-54nr", limit=9000))
    save("lotto", "mega.csv", soda("data.ny.gov", "5xaw-6ayf", limit=9000))


def languages():
    save("languages", "languoid.zip", "https://zenodo.org/records/24104033/files/glottolog_languoid.csv.zip?download=1")
    save("languages", "geo.csv", "https://zenodo.org/records/24104033/files/languages_and_dialects_geo.csv?download=1")


def electric():
    save("electric", "ev.csv", soda("data.wa.gov", "f6w7-q2d2", select="county,city,state,model_year,make,model,ev_type,cafv_type,electric_range,legislative_district", limit=500000))


def sweets():
    """The whole table of Open Food Facts goes by as a stream; only sweets, chocolate, biscuits, ice cream and sweet drinks are kept."""
    keep = ["code", "product_name", "brands", "categories_en", "countries_en", "nutriscore_grade", "nova_group", "additives_n", "additives_en", "labels_en", "main_category_en", "energy-kcal_100g", "fat_100g", "saturated-fat_100g", "sugars_100g", "salt_100g", "proteins_100g", "fiber_100g"]
    want = ("candies", "confectioneries", "chocolates", "biscuits", "ice cream", "sodas", "gummi", "sweet spreads", "breakfast cereals", "cakes")
    csv.field_size_limit(1 << 28)
    p = RAW / "sweets"
    p.mkdir(parents=True, exist_ok=True)
    n = k = 0
    with get("https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz", timeout=600) as r, open(p / "sweets.csv", "w", encoding="utf-8", newline="") as f:
        t = io.TextIOWrapper(gzip.GzipFile(fileobj=r), encoding="utf-8", errors="replace", newline="")
        head = next(t).rstrip("\n").split("\t")
        ix = [head.index(c) for c in keep]
        cat = head.index("categories_en")
        w = csv.writer(f)
        w.writerow(keep)
        for line in t:
            c = line.rstrip("\n").split("\t")
            n += 1
            if len(c) > cat and any(x in c[cat].lower() for x in want):
                w.writerow([c[i] if i < len(c) else "" for i in ix])
                k += 1
            if n % 500000 == 0:
                print("sweets", n, k, flush=True)
    print("sweets done", n, k, flush=True)


def coral():
    """The daily series of the 135 regional stations of Coral Reef Watch, one text file each."""
    h = get("https://coralreefwatch.noaa.gov/product/vs/data.php").read().decode("utf-8", "replace")
    names = sorted(set(re.findall(r"data/([\w-]+)\.txt", h)))
    with ThreadPoolExecutor(4) as e:
        list(e.map(lambda n: save("coral", n + ".txt", f"https://coralreefwatch.noaa.gov/product/vs/data/{n}.txt"), names))


def subway():
    """November 2026, hour by hour: grouping a whole day at once is too slow for the server."""
    out = RAW / "subway"
    out.mkdir(parents=True, exist_ok=True)
    hours = [f"2026-11-{d:02d}T{h:02d}:00:00" for d in range(1, 31) for h in range(24)]

    def one(t):
        u = soda("data.ny.gov", "5wq4-mkjj", select="station_complex_id,station_complex,borough,payment_method,fare_class_category,sum(ridership) as riders,sum(transfers) as transfers,max(latitude) as lat,max(longitude) as lon", where=f"transit_timestamp='{t}'", group="station_complex_id,station_complex,borough,payment_method,fare_class_category", limit=50000)
        rows = list(csv.reader(io.StringIO(get(u).read().decode("utf-8"))))
        return [[t] + r for r in rows[1:]]

    n = 0
    with ThreadPoolExecutor(4) as e, open(out / "subway.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "id", "station", "borough", "pay", "fare", "riders", "transfers", "lat", "lon"])
        for i, rows in enumerate(e.map(one, hours)):
            assert len(rows) < 50000
            w.writerows(rows)
            n += len(rows)
            if i % 120 == 0:
                print("subway", i, n, flush=True)
    print("subway done", n, flush=True)


def jget(u):
    return json.load(get(u))


def whales():
    """Only counts from OBIS: per kind of whale the records by year and by square of about 1.4 degrees."""
    out = RAW / "whales"
    out.mkdir(parents=True, exist_ok=True)
    A = "https://api.obis.org/v3/"
    kinds = jget(A + "checklist?taxonid=2688&size=500")["results"]
    (out / "kinds.json").write_text(json.dumps(kinds), encoding="utf-8")
    sp = [k for k in kinds if k.get("taxonRank") == "Species" and k["records"] > 0]

    def one(k):
        i = k["taxonID"]
        g = [[*[sum(x) / 4 for x in zip(*f["geometry"]["coordinates"][0][:4])], f["properties"]["n"]] for f in jget(f"{A}occurrence/grid/3?taxonid={i}")["features"]]
        return i, {"years": jget(f"{A}statistics/years?taxonid={i}"), "grid": g}

    with ThreadPoolExecutor(4) as e:
        (out / "species.json").write_text(json.dumps(dict(e.map(one, sp))), encoding="utf-8")
    print("whales done", len(sp), flush=True)


def butterflies():
    """Only counts from GBIF: European records under CC0 or CC BY of the six butterfly families, by species, country, month and year."""
    out = RAW / "butterflies"
    out.mkdir(parents=True, exist_ok=True)
    A = "https://api.gbif.org/v1/"
    B = A + "occurrence/search?continent=EUROPE&license=CC0_1_0&license=CC_BY_4_0&limit=0"
    fam = {"Papilionidae": 9417, "Pieridae": 5481, "Nymphalidae": 7017, "Lycaenidae": 5473, "Riodinidae": 1933999, "Hesperiidae": 6953}
    keys = [(f, int(c["name"]), c["count"]) for f, k in fam.items() for c in jget(f"{B}&taxonKey={k}&facet=speciesKey&facetLimit=1000")["facets"][0]["counts"]]
    keys = [k for k in keys if k[2] >= 50]
    print("butterflies", len(keys), "species", flush=True)

    def one(t):
        f, k, n = t
        s = jget(f"{A}species/{k}")
        v = jget(f"{A}species/{k}/vernacularNames?limit=300")["results"]
        j = jget(f"{B}&taxonKey={k}&year=1990,2026&facet=country&facet=month&facet=year&facetLimit=100")
        return dict(family=f, key=k, n=n, name=s.get("canonicalName"), english=s.get("vernacularName"), names=[(x.get("language"), x["vernacularName"]) for x in v if x.get("language") in ("eng", "pol")], facets={x["field"]: {c["name"]: c["count"] for c in x["counts"]} for x in j["facets"]})

    with ThreadPoolExecutor(5) as e:
        (out / "species.json").write_text(json.dumps(list(e.map(one, keys))), encoding="utf-8")

    def cm(c):
        return [(c, f, x["name"], x["count"]) for f, k in fam.items() for x in jget(f"{B}&taxonKey={k}&year=1990,2026&country={c}&facet=month&facetLimit=12")["facets"][0]["counts"]]

    cc = [x["name"] for x in jget(f"{B}&taxonKey=9417&taxonKey=5481&taxonKey=7017&taxonKey=5473&taxonKey=6953&facet=country&facetLimit=80")["facets"][0]["counts"]]
    with ThreadPoolExecutor(5) as e:
        (out / "country_month.json").write_text(json.dumps([r for x in e.map(cm, cc) for r in x]), encoding="utf-8")
    print("butterflies done", len(cc), "countries", flush=True)


if __name__ == "__main__":
    for x in sys.argv[2:]:
        try:
            globals()[x]()
        except Exception as e:
            print("FAILED", x, repr(e)[:300], flush=True)
