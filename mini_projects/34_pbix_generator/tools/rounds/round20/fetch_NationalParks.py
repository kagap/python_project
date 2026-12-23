"""Round 20: monthly visits of every unit of the US National Park Service, 1979 on, and the centres of the parks. python fetch_NationalParks.py RAW_DIR"""
import json
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = {"User-Agent": "data-portfolio/1.0", "Accept": "application/json"}


def jget(url, tries=6):
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180))
        except Exception as e:
            if i == tries - 1:
                raise
            print("retry", url[:120], e, flush=True)
            time.sleep(10 * (i + 1))


OUT = Path(sys.argv[1]) / "NationalParks"
OUT.mkdir(parents=True, exist_ok=True)
V = "https://irmaservices.nps.gov/Stats/v1/visitation?startMonth=01&startYear={0}&endMonth=12&endYear={0}"
G = "https://services1.arcgis.com/fBc8EJBxQRMcHlei/arcgis/rest/services/NPS_Land_Resources_Division_Boundary_and_Tract_Data_Service/FeatureServer/2/query?where=UNIT_TYPE%20like%20%27National%20Park%25%27%20OR%20UNIT_CODE%20IN%20(%27CHIR%27,%27NERI%27,%27NPSA%27)&outFields=UNIT_CODE,UNIT_NAME,STATE,REGION,UNIT_TYPE,Shape__Area&returnGeometry=false&returnCentroid=true&outSR=4326&f=json"
(OUT / "centres.json").write_text(json.dumps(jget(G)["features"]), encoding="utf-8")
with ThreadPoolExecutor(3) as e:
    rows = [r for y in e.map(lambda y: jget(V.format(y)), range(1979, 2027)) for r in y]
(OUT / "visits.json").write_text(json.dumps(rows), encoding="utf-8")
print("parks done", len(rows), max((r["Year"], r["Month"]) for r in rows), flush=True)
