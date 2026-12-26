"""Round 22: the clean table of cheese in Europe. python prep_CheeseEurope.py RAW_DIR CLEAN_DIR"""
import json
import math
import struct
import sys
import zipfile
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw

RAW, CLEAN = Path(sys.argv[1]) / "CheeseEurope", Path(sys.argv[2])
Y0 = 2024
FIRM = {"D7116": "1 Fresh", "D7111": "2 Soft", "D7112": "3 Medium soft", "D7113": "4 Medium hard", "D7114": "5 Hard", "D7115": "6 Extra hard"}
ANIMAL = {"D7121": "1 Cows", "D7122": "2 Ewes", "D7123": "3 Goats", "D7129": "4 Mixed or buffalo"}
NAME = {"EL": "Greece", "TR": "Turkey", "MK": "North Macedonia", "UK": "United Kingdom", "CZ": "Czechia"}
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
BAND = lambda v: "1 Under 10 kg" if v < 10 else "2 10 to 20 kg" if v < 20 else "3 20 to 30 kg" if v < 30 else "4 30 to 50 kg" if v < 50 else "5 Over 50 kg"


def load(n):
    j = json.loads((RAW / f"{n}.json").read_text(encoding="utf-8"))
    cats = [sorted(j["dimension"][k]["category"]["index"], key=j["dimension"][k]["category"]["index"].get) for k in j["id"]]
    rows = []
    for k, v in j["value"].items():
        q, r = int(k), []
        for c in reversed(cats):
            r.append(c[q % len(c)])
            q //= len(c)
        rows.append(r[::-1] + [v])
    NAME.update({a: b for a, b in j["dimension"]["geo"]["category"]["label"].items() if a not in NAME})
    return pd.DataFrame(rows, columns=j["id"] + ["v"])


def shapes():
    """ISO code -> rings, from the shapefile of Natural Earth."""
    z = zipfile.ZipFile(RAW / "ne" / "ne50.zip")
    shp, dbf = z.read("ne_50m_admin_0_countries.shp"), z.read("ne_50m_admin_0_countries.dbf")
    n, head, size = struct.unpack("<IHH", dbf[4:12])
    cols, p, at = {}, 32, 1
    while dbf[p] != 13:
        cols[dbf[p:p + 11].split(b"\0")[0].decode()] = (at, dbf[p + 16])
        at += dbf[p + 16]
        p += 32
    out, p = {}, 100
    for i in range(n):
        rec = dbf[head + i * size:head + (i + 1) * size]
        a, w = cols["ISO_A2_EH"]
        iso = rec[a:a + w].decode("utf-8").strip("\0 ")
        ln = struct.unpack(">I", shp[p + 4:p + 8])[0] * 2
        b = shp[p + 8:p + 8 + ln]
        p += 8 + ln
        parts, pts = struct.unpack("<II", b[36:44])
        ix = list(struct.unpack(f"<{parts}I", b[44:44 + 4 * parts])) + [pts]
        xy = struct.unpack(f"<{2 * pts}d", b[44 + 4 * parts:44 + 4 * parts + 16 * pts])
        out.setdefault(iso, []).extend([list(zip(xy[2 * s:2 * e:2], xy[2 * s + 1:2 * e:2])) for s, e in zip(ix, ix[1:])])
    return out


def laea(lon, lat, l0=math.radians(12), f0=math.radians(52)):
    lon, lat = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(f0) * math.sin(lat) + math.cos(f0) * math.cos(lat) * math.cos(lon - l0)))
    return 6371 * k * math.cos(lat) * math.sin(lon - l0), 6371 * k * (math.cos(f0) * math.sin(lat) - math.sin(f0) * math.cos(lat) * math.cos(lon - l0))


d = load("year")
d["Year_no"] = d.time.astype(int)
d = d[~d.geo.str.startswith("EU")]
people = load("people").set_index(["geo", "time"]).v
d["Country"] = d.geo.map(NAME)
d = d[~(d.geo.isin(["RO", "SK"]) & d.Year_no.lt(2000))]          # the source gives both the same numbers for 1989 to 1992: one of them must be wrong
tot = d[d.dairyprod == "D7100"].copy()
tot["People_n"] = [people.get((g, t)) for g, t in zip(tot.geo, tot.time)]
total = pd.DataFrame({"Part": "Total", "Country": tot.Country, "Year_no": tot.Year_no, "Tonnes_k": tot.v, "People_n": tot.People_n})
now = tot[tot.Year_no == Y0].set_index("geo")


def split(codes, part, col, rest):
    q = d[d.dairyprod.isin(codes) & d.Year_no.eq(Y0) & d.geo.isin(now.index)]
    out = pd.DataFrame({"Part": part, "Country": q.Country, "Year_no": Y0, col: q.dairyprod.map(codes), "Tonnes_k": q.v})
    left = (now.v - q.groupby("geo").v.sum().reindex(now.index).fillna(0)).round(2)
    print(part, "rest", left[left.abs() > 0.02].to_dict())
    left = left[left > 0.05]
    return pd.concat([out[out.Tonnes_k > 0], pd.DataFrame({"Part": part, "Country": left.index.map(NAME), "Year_no": Y0, col: rest, "Tonnes_k": left.values})])


firm, animal = split(FIRM, "Firmness", "Firmness", "7 Not published"), split(ANIMAL, "Animal", "Milk_of", "5 Not published")
old = d[d.dairyprod.isin(ANIMAL) & d.dairyprod.ne("D7121") & d.v.gt(0)]
old = pd.DataFrame({"Part": "Animal years", "Country": old.Country, "Year_no": old.Year_no, "Milk_of": old.dairyprod.map(ANIMAL), "Tonnes_k": old.v})
m = load("milk")
m = m[m.dairyprod.eq("D7100") & m.time.eq(str(Y0)) & m.geo.isin(now.index)].pivot_table(index="geo", columns="milkitem", values="v")
recipe = pd.DataFrame({"Part": "Recipe", "Country": m.index.map(NAME), "Year_no": Y0, "Tonnes_k": now.v.reindex(m.index).values, "Milk_k": m.UWM.values, "Fat_k": m.FAT.values / 1000})
c = load("month")
c = c[c.dairyprod.eq("D7121") & c.milkitem.eq("PRD") & c.time.str[:4].isin(["2023", "2024", "2025"]) & ~c.geo.str.startswith("E") | (c.geo.isin(["EE", "EL", "ES"]) & c.dairyprod.eq("D7121") & c.milkitem.eq("PRD") & c.time.str[:4].isin(["2023", "2024", "2025"]))]
c = c[c.groupby("geo").v.transform("size").eq(36) & c.groupby("geo").v.transform("sum").gt(60)]
c["mon"] = c.time.str[-2:].astype(int)
c["days"] = [29 if t == "2024-02" else DAYS[k - 1] for t, k in zip(c.time, c.mon)]
q = c.groupby(["geo", "mon"])[["v", "days"]].sum().reset_index()
a = c.groupby("geo")[["v", "days"]].sum()
month = pd.DataFrame({"Part": "Month", "Country": q.geo.map(NAME), "Month_name": q.mon.map(lambda k: MON[k - 1]), "Tonnes_k": q.v, "Index_no": ((q.v / q.days) / q.geo.map(a.v / a.days) * 100).round(1)})

per = (now.v * 1e6 / now.People_n)
ISO = {"EL": "GR", "UK": "GB"}
KM, W, H = 56, 5200, 4400          # one dot for a square of 56 km
band = {ISO.get(g, g): BAND(v) for g, v in per.items()}
nm = {ISO.get(g, g): NAME[g] for g in now.index}
near = "GB IS FI LU ME MK MT UA BY MD BA XK RU".split()
rows = []
for iso, rings in shapes().items():
    if iso not in band and iso not in near:
        continue
    im = Image.new("1", (W // 4, H // 4))
    dr = ImageDraw.Draw(im)
    for r in rings:
        if not any(-25 < x < 46 and 34 < y < 72 for x, y in r):
            continue
        xy = [laea(x, y) for x, y in r]
        dr.polygon([((x + 2700) / 4, (2200 - y) / 4) for x, y in xy], fill=1)
    n = 0
    for gx in range(-2600, 2500, KM):
        for gy in range(-2050, 2190, KM):
            if im.getpixel(((gx + 2700) // 4, (2200 - gy) // 4)):
                n += 1
                rows.append((iso, gx, gy))
    if iso in band and not n:
        print("no dot for", iso)
g = pd.DataFrame(rows, columns=["iso", "Dot_x", "Dot_y"])
g = g[~(g.iso.eq("RU") & g.Dot_x.gt(1900))]
dot = pd.DataFrame({"Part": "Dot", "Country": g.iso.map(nm).fillna("No figure for 2024"), "Per_band": g.iso.map(band).fillna("6 No figure"), "Dot_x": g.Dot_x, "Dot_y": g.Dot_y})
dot["Dot"] = [f"{c} {i}" for i, c in enumerate(dot.Country)]
t = pd.concat([total, firm, animal, old, recipe, month, dot])
t["Per_band"] = t.Per_band.fillna(t.Country.map({NAME[k]: BAND(v) for k, v in per.items()}))
for k in ("Firmness", "Milk_of", "Month_name", "Per_band", "Dot"):
    t[k] = t[k].fillna("(all)")
for k in ("Year_no", "People_n"):
    t[k] = t[k].astype("Int64")
t.to_csv(CLEAN / "cheeseeurope.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), "total", now.v.sum(), len(now), per.round(1).to_dict())
print((firm.groupby("Firmness").Tonnes_k.sum() / now.v.sum() * 100).round(1).to_dict(), (animal.groupby("Milk_of").Tonnes_k.sum()).round(1).to_dict())
print(recipe.assign(f=recipe.Fat_k / recipe.Tonnes_k * 100, m=recipe.Milk_k / recipe.Tonnes_k).set_index("Country")[["f", "m"]].round(1).T.to_string())
print(month.pivot_table(index="Country", columns="Month_name", values="Index_no").to_string())
b = total.pivot_table(index="Country", columns="Year_no", values="Tonnes_k")
print(b[[1960, 1985, 1988, 1989, 1990, 1991, 1992, 2004, 2014, 2024]].to_string())
