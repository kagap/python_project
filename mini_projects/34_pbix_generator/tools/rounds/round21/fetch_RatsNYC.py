"""Round 21: rat inspections in New York, added up on the server; only the follow-up visits need single rows, without addresses. python fetch_RatsNYC.py RAW_DIR"""
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAW = Path(sys.argv[1]) / "RatsNYC"
RAW.mkdir(parents=True, exist_ok=True)
ONLY = sys.argv[2:]                 # names of queries, none = all
SPAN = "inspection_date between '2010-01-01T00:00:00' and '2026-12-20T23:59:59'"
FIRST = f"{SPAN} and inspection_type='Initial'"
Y = "date_extract_y(inspection_date) as y"
Q = {
    "month": (f"date_trunc_ym(inspection_date) as ym,borough,result,count(*) as n", "ym,borough,result", FIRST),
    "nta": (f"borough,nta,{Y},result,count(*) as n", "borough,nta,y,result", FIRST),
    "grid": ("round(latitude*300,0) as a,round(longitude*225,0) as o,borough,count(*) as n,sum(case(result like '%Rat Activity%',1,true,0)) as rat,count(distinct bbl) as lots", "a,o,borough", FIRST + " and latitude is not null and inspection_date>='2022-01-01'"),
    "signs": (f"observations,{Y},borough,count(*) as n", "observations,y,borough", FIRST + " and result like '%Rat Activity%'"),
    "work": (f"inspection_type,result,{Y},borough,count(*) as n", "inspection_type,result,y,borough", SPAN),
    "total": ("inspection_type,count(*) as n,min(inspection_date) as a,max(inspection_date) as b", "inspection_type", None),
}
for y in range(2010, 2027):
    Q[f"visits_{y}"] = ("job_id,bbl,inspection_date,inspection_type,result", None, f"date_extract_y(inspection_date)={y} and bbl is not null and (inspection_type='Compliance' or (inspection_type='Initial' and result<>'Passed')) and {SPAN}")


def one(k):
    sel, grp, where = Q[k]
    q = {"$select": sel, "$limit": 900000, **({"$group": grp} if grp else {"$order": "job_id,inspection_date"}), **({"$where": where} if where else {})}
    u = "https://data.cityofnewyork.us/resource/p937-wjvj.csv?" + urllib.parse.urlencode(q)
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=300).read()
            break
        except Exception as e:
            print("retry", k, e, flush=True)
            time.sleep(10 * (i + 1))
    else:
        raise SystemExit(f"no answer for {k}")
    (RAW / f"{k}.csv").write_bytes(b)
    return k, len(b), b.count(b"\n")


with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, ONLY or Q):
        print(*r, flush=True)
