"""Round 22: the clean table of waste in Europe. python -I prep_WasteEurope.py RAW_DIR CLEAN_DIR"""
import math
import struct
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "WasteEurope", Path(sys.argv[2])
NAME = dict(x.split("=") for x in "AL=Albania,AT=Austria,BA=Bosnia and Herzegovina,BE=Belgium,BG=Bulgaria,CH=Switzerland,CY=Cyprus,CZ=Czechia,DE=Germany,DK=Denmark,EE=Estonia,EL=Greece,ES=Spain,EU27_2020=EU (27 countries),FI=Finland,FR=France,HR=Croatia,HU=Hungary,IE=Ireland,IS=Iceland,IT=Italy,LI=Liechtenstein,LT=Lithuania,LU=Luxembourg,LV=Latvia,ME=Montenegro,MK=North Macedonia,MT=Malta,NL=Netherlands,NO=Norway,PL=Poland,PT=Portugal,RO=Romania,RS=Serbia,SE=Sweden,SI=Slovenia,SK=Slovakia,TR=Turkey,XK=Kosovo".split(","))
EU = set("AT BE BG CY CZ DE DK EE EL ES FI FR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split())


def read(c):
    d = pd.read_csv(RAW / f"{c}.tsv", sep="\t", dtype=str, keep_default_na=False)
    k = d.columns[0].split("\\")[0].split(",")
    x = d.iloc[:, 0].str.split(",", expand=True)
    x.columns = k
    v = d.iloc[:, 1:]
    v.columns = [int(q) for q in v.columns]
    m = pd.concat([x, v], axis=1).melt(id_vars=k, var_name="Year_no", value_name="raw")
    p = m.raw.str.strip().str.split(" ", n=1, expand=True)
    m["v"], m["flag"] = pd.to_numeric(p[0], errors="coerce"), p[1].fillna("")
    return m[m.v.notna() & m.geo.isin(NAME)]


def table(m, part, **cols):
    t = pd.DataFrame({"Part": part, "geo": m.geo, "Year_no": m.Year_no.astype(int), "flag": m.flag})
    for k, v in cols.items():
        t[k] = v
    last = t[t.Year_no.ge(2022)].groupby("geo").Year_no.transform("max")          # the newest year of a country, not older than 2022
    t["Newest"] = (t.Year_no == last.reindex(t.index)).map({True: "Yes", False: "No"})
    return t


w = read("env_wasmun")
TRT = {"RCY_M": "1 Recycled", "RCY_C_D": "2 Composted or digested", "DSP_I_RCV_E": "3 Burnt", "DSP_L_OTH": "4 Landfilled or dumped"}
kg = w[w.unit.eq("KG_HAB")]
made, tr = kg[kg.wst_oper.eq("GEN")], kg[kg.wst_oper.isin(TRT)]
full = tr.groupby(["geo", "Year_no"]).wst_oper.transform("nunique").eq(4)           # only years with all four ways of treatment
tr = tr[full]
rate = read("cei_wm011")
rt = table(rate, "Recycling rate", Rate=rate.v / 100)
band = lambda v: "1 Under 15%" if v < 15 else "2 15 to 30%" if v < 30 else "3 30 to 45%" if v < 45 else "4 45 to 55%" if v < 55 else "5 55% or more"
now = rt[rt.Newest.eq("Yes")].set_index("geo").Rate.mul(100).round(1)
MAT = {"W150101": "Paper and cardboard", "W150102": "Plastic", "W150107": "Glass", "W150103": "Wood", "W150104": "Metal"}
k = read("env_waspac")
k = k[k.waste.isin([*MAT, "W1501"]) & k.geo.ne("LI")]
pk = k[k.unit.eq("KG_HAB") & k.wst_oper.eq("GEN")]
pr = read("cei_wm020")
pr = pr[pr.geo.ne("LI")]
f = read("env_wasfw")
SRC = {"HH": "1 Homes", "I55_I56_N-S_FOOD": "2 Restaurants and canteens", "G46_G47_FOOD": "3 Shops", "C10_C11": "4 Food factories", "A01_A03_FOOD": "5 Farms and fishing"}
f = f[f.unit.eq("KG_HAB") & f.nace_r2.isin([*SRC, "TOT"])]
mat = lambda x: x.waste.map(MAT).fillna("All packaging")
t = [table(made, "Thrown away", Kg=made.v), table(tr, "Treated", Kg=tr.v, Treatment=tr.wst_oper.map(TRT)), rt, table(pk, "Packaging", Kg=pk.v, Material=mat(pk)), table(pr, "Packaging recycled", Rate=pr.v / 100, Material=mat(pr)), table(f, "Food", Kg=f.v, Food_source=f.nace_r2.map(SRC).fillna("All sources"))]
t = pd.concat(t)

# the map: Natural Earth 1:50m, a dot for each square of about 55 km, equal-area projection
z = zipfile.ZipFile(RAW / "ne" / "a.zip")
shp, dbf = z.read("ne_50m_admin_0_countries.shp"), z.read("ne_50m_admin_0_countries.dbf")
nrec, hl, rl = struct.unpack("<IHH", dbf[4:12])
fields, p, o = {}, 32, 1
while dbf[p] != 13:
    fields[dbf[p:p + 11].split(b"\0")[0].decode()] = (o, dbf[p + 16])
    o += dbf[p + 16]
    p += 32
get = lambda i, c: dbf[hl + i * rl + fields[c][0]:hl + i * rl + fields[c][0] + fields[c][1]].decode("utf-8", "replace").strip("\0 ")
LA, LO = math.radians(52), math.radians(12)


def proj(lon, lat):
    a, b = math.radians(lat), math.radians(lon) - LO
    q = math.sqrt(2 / (1 + math.sin(LA) * math.sin(a) + math.cos(LA) * math.cos(a) * math.cos(b)))
    return 6371 * q * math.cos(a) * math.sin(b), 6371 * q * (math.cos(LA) * math.sin(a) - math.sin(LA) * math.cos(a) * math.cos(b))


STEP, X, Y = 54, (-2500, 2050), (-2050, 2250)
dots, p, i = {}, 100, 0
while p < len(shp):
    ln = struct.unpack(">I", shp[p + 4:p + 8])[0] * 2
    b, iso, name = shp[p + 8:p + 8 + ln], get(i, "ISO_A2_EH"), get(i, "NAME")
    iso = {"GR": "EL"}.get(iso, "XK" if name == "Kosovo" else iso)
    if struct.unpack("<I", b[:4])[0] == 5 and (iso in NAME or get(i, "CONTINENT") == "Europe" or name in ("N. Cyprus", "Syria", "Georgia")):
        np_, npt = struct.unpack("<II", b[36:44])
        parts = [*struct.unpack(f"<{np_}I", b[44:44 + 4 * np_]), npt]
        pts = struct.unpack(f"<{2 * npt}d", b[44 + 4 * np_:44 + 4 * np_ + 16 * npt])
        for a, e in zip(parts, parts[1:]):
            r = [(pts[2 * j], pts[2 * j + 1]) for j in range(a, e)]
            if not any(-26 < q[0] < 46 and 33 < q[1] < 72 for q in r):
                continue
            r = [proj(max(-60, min(80, q[0])), q[1]) for q in r]
            for gy in range(math.ceil(max(Y[0], min(q[1] for q in r)) / STEP), math.floor(min(Y[1], max(q[1] for q in r)) / STEP) + 1):
                cy = gy * STEP + .01
                xs = sorted(u[0] + (cy - u[1]) * (v[0] - u[0]) / (v[1] - u[1]) for u, v in zip(r, r[1:]) if (u[1] > cy) != (v[1] > cy))
                for l, h in zip(xs[::2], xs[1::2]):
                    for gx in range(math.ceil(max(l, X[0]) / STEP), math.floor(min(h, X[1]) / STEP) + 1):
                        dots[gx, gy] = iso
    p += 8 + ln
    i += 1
SMALL = {"MT": (14.4, 35.9), "LU": (6.1, 49.8), "CY": (33.2, 35.0)}          # too small for the grid
for c, q in SMALL.items():
    if c not in dots.values():
        x, y = proj(*q)
        dots[round(x / STEP), round(y / STEP)] = c
NO = "6 No recent number"
g = pd.DataFrame([(x * STEP, y * STEP, c) for (x, y), c in dots.items()], columns=["Dot_x", "Dot_y", "geo"])
g["Part"], g["Band"], g["Dot"] = "Map", g.geo.map(lambda c: band(now[c]) if c in now else NO), ["Dot " + str(i) for i in range(len(g))]
g["Country"] = g.geo.map(NAME).fillna("Not in the data")
t["Country"] = t.geo.map(NAME)
t["Band"] = t.geo.map(lambda c: band(now[c]) if c in now else NO)
t = pd.concat([t, g])
t["Area"] = t.geo.map(lambda c: "EU total" if c == "EU27_2020" else "EU country" if c in EU else "Other country" if c in NAME else "Not in the data")
t["Note"] = t.flag.map(lambda v: "" if v != v else "; ".join(n for q, n in (("e", "estimated"), ("b", "break in the series"), ("i", "see the notes of Eurostat"), ("p", "provisional"), ("d", "definition differs"), ("s", "Eurostat estimate")) if q in v))
t["Note"] = t.Note.replace("", "none").fillna("none")
for c in ("Treatment", "Material", "Food_source", "Newest", "Dot"):
    t[c] = t[c].fillna("(all)")
t["Year_no"] = t.Year_no.astype("Int64")
t["Rate"] = t.Rate.round(4)
t = t[["Part", "Country", "Area", "Year_no", "Newest", "Kg", "Rate", "Note", "Treatment", "Material", "Food_source", "Band", "Dot_x", "Dot_y", "Dot"]]
t.to_csv(CLEAN / "waste.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), now.sort_values().to_dict(), g.Band.value_counts().to_dict())
print(sorted(set(NAME) - set(g.geo)), t[(t.Newest == "Yes") & t.Year_no.lt(2024)].groupby("Part").Country.unique().to_dict())
