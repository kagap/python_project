"""Round 23: the clean table of the airports of Europe. python -I prep_AirportsEurope.py RAW_DIR CLEAN_DIR"""
import gzip
import math
import re
import struct
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "AirportsEurope", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
LAND = dict(AT="Austria", BA="Bosnia and Herzegovina", BE="Belgium", BG="Bulgaria", CH="Switzerland", CY="Cyprus", CZ="Czechia", DE="Germany", DK="Denmark", EE="Estonia", EL="Greece", ES="Spain", FI="Finland", FR="France", HR="Croatia", HU="Hungary", IE="Ireland", IS="Iceland", IT="Italy", LT="Lithuania", LU="Luxembourg", LV="Latvia", ME="Montenegro", MK="North Macedonia", MT="Malta", NL="Netherlands", NO="Norway", PL="Poland", PT="Portugal", RO="Romania", RS="Serbia", SE="Sweden", SI="Slovenia", SK="Slovakia", TR="Türkiye", UK="United Kingdom", XK="Kosovo")
# codes that are empty, old or wrong in the file of 2013, put in by hand; Istanbul opened in 2018 and its place is approximate
FIX = dict(LTFM="IST", LTBA="ISL", LTFJ="SAW", LGAV="ATH", EDDB="BER", ENGM="OSL", LTDB="COV", EPMO="WMI", LFSB="BSL")
PLACE = dict(LTFM=(28.74, 41.27))
CITY = dict(IST="Istanbul", SAW="Istanbul Sabiha", CDG="Paris CDG", AMS="Amsterdam", MAD="Madrid", FRA="Frankfurt", BCN="Barcelona", FCO="Rome", MUC="Munich", AYT="Antalya", DUB="Dublin", LIS="Lisbon", ORY="Paris Orly", PMI="Palma", ATH="Athens", ZRH="Zurich", VIE="Vienna",
            KTT="Kittilä", RVN="Rovaniemi", INN="Innsbruck", TFS="Tenerife South", SPU="Split", RHO="Rhodes", DBV="Dubrovnik", KGS="Kos", CFU="Corfu", JMK="Mykonos", BOJ="Burgas", ZTH="Zakynthos", ZAD="Zadar", REU="Reus", PVK="Preveza", JTR="Santorini")
SEASON = "KTT RVN INN TFS CDG FCO PMI SPU RHO DBV CFU JMK BOJ ZTH ZAD REU PVK".split()

rows = []
with gzip.open(RAW / "full.tsv.gz", "rt", encoding="utf8") as f:
    head = [x.strip() for x in f.readline().split("\t")][1:]
    for line in f:
        k, *v = line.rstrip("\n").split("\t")
        freq, unit, meas, a, sched, cov = k.split(",")
        if unit != "PAS" or meas != "PAS_CRD" or sched != "TOTAL" or cov not in ("TOTAL", "NAT") or (freq, len(head[0])) == ("Q", 4) or freq == "Q" or "_OTH" in a:
            continue
        for p, x in zip(head, v):
            n = x.strip().split(" ")[0]
            if n != ":" and len(p) == (4 if freq == "A" else 7):
                rows.append((freq, a, cov, p, int(float(n))))
d = pd.DataFrame(rows, columns=["f", "a", "cov", "p", "n"])


def dbf(b):
    n, hl, rl = struct.unpack("<IHH", b[4:12])
    f, p = [], 32
    while b[p] != 13:
        f.append((b[p:p + 11].split(b"\0")[0].decode(), b[p + 16]))
        p += 32
    for i in range(n):
        r, o, q = b[hl + i * rl + 1:hl + (i + 1) * rl], {}, 0
        for c, w in f:
            o[c] = r[q:q + w].decode("latin-1").strip()
            q += w
        yield o


g = pd.DataFrame(dbf(zipfile.ZipFile(RAW / "Airports-2013-SHP.zip").read("SHAPE/AIRP_PT_2013.dbf"))).drop_duplicates("AIRP_ICAO_").set_index("AIRP_ICAO_")
names = dict(x.rstrip("\n").split("\t") for x in open(RAW / "rep.tsv", encoding="utf8"))
tidy = lambda s: re.sub(r"\s+", " ", re.sub(r"[A-Za-zÀ-ÿ]+", lambda m: m[0].capitalize(), s.replace(" airport", ""))).strip()
year = d[(d.f == "A") & (d["cov"] == "TOTAL")]
wide = year.pivot(index="a", columns="p", values="n")
nat = d[(d.f == "A") & (d["cov"] == "NAT") & (d.p == "2025")].set_index("a").n
wide.loc["DE_EDDB", "2019"] += wide.loc["DE_EDDT", "2019"]          # Berlin Tegel closed in 2020: Schoenefeld and Tegel together against the new airport
wide.loc["CH_LFSB"] = wide.loc["CH_LFSB"] + wide.loc["FR_LFSB"]          # Basel-Mulhouse: Switzerland and France report a part each
wide.loc["FR_LFSB", "2025"] = None
print("Tegel 2019", wide.loc["DE_EDDT", "2019"])
ap = wide[wide["2025"].gt(0)].copy()
icao = ap.index.str[3:]
code = [FIX.get(i) or (g.IATA_CODE.get(i) or "") for i in icao]
lon = [PLACE[i][0] if i in PLACE else float(g.LON_EUR.get(i, "nan") or "nan") for i in icao]
lat = [PLACE[i][1] if i in PLACE else float(g.LAT_EUR.get(i, "nan") or "nan") for i in icao]
A = pd.DataFrame({"Part": "Airport", "Airport": [tidy(names[a]) for a in ap.index], "Code": [c or i for c, i in zip(code, icao)], "Country": [LAND[a[:2]] for a in ap.index], "Year_no": 2025, "Passengers_n": ap["2025"].astype(int).values, "Passengers_2019": ap["2019"].values, "National_n": nat.reindex(ap.index).values, "Lon": lon, "Lat": lat})
A["Against_2019"] = ["3 No figure for 2019" if not o > 0 else "1 More passengers than in 2019" if n > o else "2 Fewer passengers than in 2019" for n, o in zip(A.Passengers_n, A.Passengers_2019)]
A["Code_and_city"] = [f"{c} {CITY[c]}" if c in CITY else c for c in A.Code]
cos = math.cos(math.radians(52))
A["Map_x"] = (A.Lon * cos).round(4)
A["Map_y"] = [round(math.degrees(math.log(math.tan(math.pi / 4 + math.radians(v) / 2))) * cos, 4) if v == v else None for v in A.Lat]
name = dict(zip(ap.index, A.Airport))
key = dict(zip(ap.index, A.Code))
old = year[~((year.p == "2025") & year.a.isin([*ap.index, "FR_LFSB"])) & year.n.gt(0)]
Y = pd.DataFrame({"Part": "Earlier year", "Airport": [tidy(names.get(a, a)) for a in old.a], "Code": [key.get(a, FIX.get(a[3:]) or g.IATA_CODE.get(a[3:]) or a[3:]) for a in old.a], "Country": old.a.str[:2].map(LAND), "Year_no": old.p.astype(int), "Passengers_n": old.n})
m = d[(d.f == "M") & (d["cov"] == "TOTAL")]
back = {v: k for k, v in key.items()}
s = m[m.a.isin([back[c] for c in SEASON]) & (m.p.str[:4] == "2025")]
S = pd.DataFrame({"Part": "Month 2025", "Airport": s.a.map(name), "Code": s.a.map(key), "Country": s.a.str[:2].map(LAND), "Year_no": 2025, "Month_name": s.p.str[5:].astype(int).map(lambda i: MON[i - 1]), "Passengers_n": s.n, "Share_of_year": s.n / s.groupby("a").n.transform("sum")})
S["Code_and_city"] = [f"{SEASON.index(c) + 1:02d} {c} {CITY[c]}" for c in S.Code]
e = m[~m.a.str[:2].isin(["UK", "TR", "BA", "ME", "MK", "RS", "XK"]) & m.p.between("2010-01", "2025-12")]
print("countries in the month line", e.a.str[:2].nunique(), e.groupby("p").a.apply(lambda x: x.str[:2].nunique()).value_counts().to_dict())
e = e.groupby("p", as_index=False).n.sum()
E = pd.DataFrame({"Part": "All airports by month", "Year_no": e.p.str[:4].astype(int), "Date": e.p + "-01", "Month_name": e.p.str[5:].astype(int).map(lambda i: MON[i - 1]), "Passengers_n": e.n})
t = pd.concat([A, Y, S, E])
for c in ("Airport", "Code", "Country", "Month_name", "Against_2019", "Code_and_city"):
    t[c] = t[c].fillna("(all)")
t["Date"] = t.Date.fillna("")
for c in ("Year_no", "Passengers_n", "Passengers_2019", "National_n"):
    t[c] = t[c].astype("Int64")
t["Share_of_year"] = t.Share_of_year.round(5)
t = t[["Part", "Airport", "Code", "Country", "Year_no", "Date", "Month_name", "Passengers_n", "Passengers_2019", "National_n", "Share_of_year", "Against_2019", "Code_and_city", "Map_x", "Map_y"]]
t.to_csv(CLEAN / "airports.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), A.Against_2019.value_counts().to_dict(), "no place", A.Lon.isna().sum())
c = A[A.Passengers_2019.notna()].groupby("Country")[["Passengers_n", "Passengers_2019"]].sum()
c["r"] = c.Passengers_n / c.Passengers_2019
print(c.sort_values("r").to_string(), A[A.Passengers_2019.ge(1e7)].assign(r=lambda x: x.Passengers_n / x.Passengers_2019 - 1).sort_values("r")[["Code", "r"]].to_string())
print(A.Map_x.describe(), A.Map_y.describe(), S.pivot(index="Code_and_city", columns="Month_name", values="Passengers_n").to_string())
print("same code twice", A[A.duplicated("Code", keep=False)][["Airport", "Code"]].to_string())
