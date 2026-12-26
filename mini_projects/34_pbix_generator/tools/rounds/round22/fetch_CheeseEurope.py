"""Round 22: cheese made in Europe, Eurostat. python fetch_CheeseEurope.py RAW_DIR"""
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "CheeseEurope"
RAW.mkdir(parents=True, exist_ok=True)
B = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
KINDS = "D7100 D7111 D7112 D7113 D7114 D7115 D7116 D7121 D7122 D7123 D7129 D7200 D1110D D1120D D1130D D1140D".split()
Q = {
    "year": "apro_mk_pobta?" + "".join(f"&dairyprod={k}" for k in KINDS) + "&milkitem=PRD",
    "milk": "apro_mk_pobta?" + "".join(f"&dairyprod={k}" for k in ("D7100", "D6100", "D2100", "D1110D")) + "&milkitem=UWM&milkitem=FAT&milkitem=PTEN&sinceTimePeriod=2000",
    "month": "apro_mk_colm?dairyprod=D7121&dairyprod=D1110D&dairyprod=D7100&sinceTimePeriod=2010-01",
    "people": "demo_gind?indic_de=JAN&sinceTimePeriod=1968",
}
for k, q in Q.items():
    for i in range(4):
        try:
            t = time.time()
            b = urllib.request.urlopen(urllib.request.Request(B + q.replace("?&", "?") + "&format=JSON&lang=EN", headers={"User-Agent": "data-portfolio/1.0"}), timeout=200).read()
            break
        except Exception as e:
            print("retry", k, e, flush=True)
            time.sleep(8)
    else:
        raise SystemExit("failed " + k)
    (RAW / f"{k}.json").write_bytes(b)
    print(k, len(b), round(time.time() - t, 1), flush=True)
(RAW / "ne").mkdir(exist_ok=True)          # the shapes of the countries: Natural Earth, public domain
u = "https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_0_countries.zip"
(RAW / "ne" / "ne50.zip").write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=100).read())
