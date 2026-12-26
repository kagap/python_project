"""Round 23: the clean table of the beach litter. python -I prep_BeachLitter.py RAW_DIR CLEAN_DIR (needs ne/a.zip in the raw folder: Natural Earth 1:50m countries)"""
import math
import re
import struct
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "BeachLitter", Path(sys.argv[2])
# kinds that later files split in two; a survey gives the main kind, the parts, or both, so the larger one is taken
SPLIT = {6: (610, 620), 21: (211, 212), 34: (341, 342), 117: (1171, 1172), 46: (461, 462), 47: (471, 472), 32: (321, 322), 33: (331, 332), 98: (981, 982)}
ITEM = {117: "Plastic and foam bits under 2.5 cm", 46: "Plastic and foam pieces, 2.5 to 50 cm", 47: "Plastic and foam pieces over 50 cm", 32: "String and cord", 31: "Rope", 33: "Tangled nets and cord", 115: "Small pieces of fishing net", 116: "Large pieces of fishing net", 15: "Caps and lids", 98: "Cotton bud sticks", 19: "Crisp and sweet packets, lolly sticks",
        64: "Cigarette ends", 28: "Oyster nets", 4: "Drink bottles", 45: "Foam sponge", 6: "Food containers", 43: "Shotgun cartridges", 39: "Strapping bands", 22: "Cutlery, trays and straws", 91: "Glass bottles", 40: "Industrial packaging", 2: "Shopping bags", 3: "Small plastic bags", 21: "Plastic cups", 20: "Toys and party poppers", 49: "Balloons", 16: "Cigarette lighters",
        44: "Plastic shoes and sandals", 78: "Drink cans", 48: "Other plastic", 102: "Other sanitary items", 93: "Other glass", 74: "Other wood under 50 cm", 5: "Cleaner bottles", 7: "Cosmetics bottles", 37: "Floats and buoys", 113: "Work gloves", 114: "Fish tags", 17: "Pens", 18: "Combs and sunglasses"}
MAT = {"San": "Sanitary", "Med": "Medical", "Faeces": "Dog waste bags", "Paper": "Paper"}
A = []
for f in sorted(RAW.glob("ospar_marine*100m*.xlsx")) + sorted(RAW.glob("ospar_survey100m_data_2016*.csv")):
    old = f.suffix == ".csv"
    d = pd.read_csv(f, low_memory=False, encoding="latin-1") if old else pd.read_excel(f)
    c = {x: int(re.search(r"\[(\d+)\]", x)[1]) for x in d.columns if "[" in x}
    mat = {v: k.split(":")[0] for k, v in c.items()}
    n = d[list(c)].apply(pd.to_numeric, errors="coerce").fillna(0).clip(lower=0)
    n.columns = list(c.values())
    for k, (a, b) in SPLIT.items():
        if a in n:
            n[k] = n[[k]].assign(q=n[a] + n[b]).max(axis=1)
    n = n[[k for k in n if k < 122 and not 108 <= k <= 111]]          # no wax and other pollutants (108 to 111), no survey remarks (200 and up)
    n.insert(0, "code", d["RefNo" if old else "Beach ID"].str.strip())
    n.insert(1, "date", d["Survey date"].map(lambda v: pd.to_datetime(v, dayfirst=True) if isinstance(v, str) else pd.Timestamp(v)))
    n.insert(2, "country", d.Country)
    n.insert(3, "name", d["Beach name"].str.strip())
    n.insert(4, "sea", d.Region.str[3:])
    n.insert(5, "src", int(not old))
    n.insert(6, "la", None if old else d["100m Start N/S"].astype(str))
    n.insert(7, "lo", None if old else d["100m Start E/W"].astype(str))
    A.append(n)
t = pd.concat(A, ignore_index=True)
K = [k for k in t if isinstance(k, int)]
t = t.sort_values("src", kind="stable").drop_duplicates(["code", "date"], keep="last")
t["n"], t["y"] = t[K].sum(axis=1), t.date.dt.year
t = t[t.y >= 2010].copy()
t["country"] = t.country.replace({"Denmark (incl. the Faeroe Islands)": "Denmark"}).mask(t.code.str.startswith("GRL"), "Greenland")
last = t.sort_values("date").drop_duplicates("code", keep="last").set_index("code")
for c in ("name", "sea", "country"):
    t[c] = t.code.map(last[c])
EDS = t.code.eq("SE005")


def deg(s):
    q = [float(x) for x in re.findall(r"\d+(?:[.,]\d+)?", s.replace(",", "."))]
    v = sum(x / 60 ** i for i, x in enumerate(q[:3])) if q else None
    return -v if v is not None and re.search(r"[WS]", s) else v, len(q)


pos = {}
for r in t[t.la.notna()].itertuples():
    (a, na), (o, no) = deg(r.la), deg(r.lo)
    if na and no and min(na, no) >= pos.get(r.code, (0, 0, 0))[2]:
        pos[r.code] = (a, o, min(na, no))
LA, LO = math.radians(54), math.radians(0)


def proj(lon, lat):
    a, b = math.radians(lat), math.radians(lon) - LO
    q = math.sqrt(2 / (1 + math.sin(LA) * math.sin(a) + math.cos(LA) * math.cos(a) * math.cos(b)))
    return 6371 * q * math.cos(a) * math.sin(b), 6371 * q * (math.cos(LA) * math.sin(a) - math.sin(LA) * math.cos(a) * math.cos(b))


STEP, X, Y = 50, (-1750, 1300), (-2050, 1950)
z = zipfile.ZipFile(RAW / "ne" / "a.zip")
shp = z.read("ne_50m_admin_0_countries.shp")
dots, p = set(), 100
while p < len(shp):
    ln = struct.unpack(">I", shp[p + 4:p + 8])[0] * 2
    b = shp[p + 8:p + 8 + ln]
    if struct.unpack("<I", b[:4])[0] == 5:
        np_, npt = struct.unpack("<II", b[36:44])
        parts = [*struct.unpack(f"<{np_}I", b[44:44 + 4 * np_]), npt]
        pts = struct.unpack(f"<{2 * npt}d", b[44 + 4 * np_:44 + 4 * np_ + 16 * npt])
        for a, e in zip(parts, parts[1:]):
            r = [(pts[2 * j], pts[2 * j + 1]) for j in range(a, e)]
            if not any(-26 < q[0] < 40 and 34 < q[1] < 73 for q in r):
                continue
            r = [proj(max(-60, min(80, q[0])), q[1]) for q in r]
            for gy in range(math.ceil(max(Y[0], min(q[1] for q in r)) / STEP), math.floor(min(Y[1], max(q[1] for q in r)) / STEP) + 1):
                cy = gy * STEP + .01
                xs = sorted(u[0] + (cy - u[1]) * (v[0] - u[0]) / (v[1] - u[1]) for u, v in zip(r, r[1:]) if (u[1] > cy) != (v[1] > cy))
                for l, h in zip(xs[::2], xs[1::2]):
                    dots |= {(gx, gy) for gx in range(math.ceil(max(l, X[0]) / STEP), math.floor(min(h, X[1]) / STEP) + 1)}
    p += 8 + ln
land = pd.DataFrame([(x * STEP, y * STEP) for x, y in sorted(dots)], columns=["Map_e", "Map_n"])
land["Part"], land["Band"], land["Dot"] = "Map", "Land", [f"Land {i}" for i in range(len(land))]

R = t[t.y.between(2018, 2023)]
g = R.groupby("code").agg(med=("n", "median"), k=("n", "size"))
band = lambda v: "1 Up to 100" if v <= 100 else "2 100 to 300" if v <= 300 else "3 300 to 1,000" if v <= 1000 else "4 Over 1,000"
print("beaches 2018-2023", len(g), "without a position", [c for c in g.index if c not in pos])
m = pd.DataFrame([(c, *proj(pos[c][1], pos[c][0]), g.med[c], g.k[c]) for c in g.index if c in pos], columns=["code", "Map_e", "Map_n", "Median_pieces", "Surveys_n"])
inside = m.Map_e.between(*X) & m.Map_n.between(*Y)
print("off the map", (~inside).sum(), sorted(last.name[c] for c in m.code[~inside]))
m = m[inside]
m["Part"], m["Band"], m["Beach"], m["Country"], m["Sea"] = "Map", m.Median_pieces.map(band), m.code.map(last.name), m.code.map(last.country), m.code.map(last.sea)
m["Dot"] = m.Beach + ", " + m.Country
s = pd.DataFrame({"Part": "Survey", "Beach": t.name, "Country": t.country, "Sea": t.sea, "Survey_date": t.date.dt.strftime("%Y-%m-%d"), "Year_no": t.y, "Pieces": t.n})
lab = lambda k: ITEM.get(k, "All other kinds")
q = R.assign(Place=EDS.map({True: "Edsvik", False: "Other beaches"})).melt(id_vars=["code", "date", "y", "Place"], value_vars=K, var_name="k", value_name="v")
q["Item"], q["Material"] = q.k.map(lab), q.k.map(mat).replace(MAT)
q = q.groupby(["code", "date", "y", "Place", "Item", "Material"], as_index=False).v.sum()
i = q.groupby(["y", "Place", "Item", "Material"], as_index=False).agg(Pieces=("v", "sum"), Found_n=("v", lambda v: int((v > 0).sum())), Surveys_n=("v", "size")).rename(columns={"y": "Year_no"})
i["Part"] = "Item"
same = R.groupby("code").y.nunique()
same = same[same == 6].index
w = R[R.code.isin(same)].groupby(["code", "y"])[K].mean().groupby("y").mean()
w = w.T.groupby(lab).sum().T.reset_index().melt(id_vars="y", var_name="Item", value_name="Per_100m").rename(columns={"y": "Year_no"})
w["Part"] = "Same beaches"
print("same beaches", len(same), w[w.Item.isin(["Cotton bud sticks", "Balloons", "Cutlery, trays and straws"])].pivot(index="Year_no", columns="Item", values="Per_100m"))
o = pd.concat([s, i, w, m.drop(columns="code"), land])
for c in ("Beach", "Country", "Sea", "Item", "Material", "Place", "Band", "Dot"):
    o[c] = o[c].fillna("(all)")
o["Survey_date"] = o.Survey_date.fillna("")
for c in ("Year_no", "Found_n", "Surveys_n"):
    o[c] = o[c].astype("Int64")
for c, k in (("Pieces", 0), ("Per_100m", 3), ("Median_pieces", 1), ("Map_e", 1), ("Map_n", 1)):
    o[c] = o[c].round(k)
o[["Part", "Beach", "Country", "Sea", "Survey_date", "Year_no", "Item", "Material", "Place", "Pieces", "Found_n", "Surveys_n", "Per_100m", "Median_pieces", "Band", "Map_e", "Map_n", "Dot"]].to_csv(CLEAN / "litter.csv", index=False)
print(len(o), o.Part.value_counts().to_dict(), len(land), m.Band.value_counts().to_dict())
x = i[i.Place.eq("Other beaches")]
print("share w/o Edsvik", (x.groupby("Item").Pieces.sum() / x.Pieces.sum()).sort_values(ascending=False).head(20).round(4).to_dict())
f = i.groupby("Item")[["Found_n", "Surveys_n"]].sum()
print("found", (f.Found_n / f.Surveys_n).sort_values(ascending=False).round(3).to_dict())
print(x.groupby("Material").Pieces.sum() / x.Pieces.sum())
print(R.groupby("country").n.agg(["median", "size"]).join(R.groupby("country").code.nunique()), R.n.median(), (R.n > 20).mean(), len(R))
