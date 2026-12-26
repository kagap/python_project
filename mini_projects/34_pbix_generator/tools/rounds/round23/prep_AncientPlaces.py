"""Round 23: the clean table of the ancient places. python -I prep_AncientPlaces.py RAW_DIR CLEAN_DIR"""
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

RAW, CLEAN = Path(sys.argv[1]) / "AncientPlaces", Path(sys.argv[2])
CX, CY = 0.8, 0.62                          # size of a stone of the map in degrees
R = 20                                      # squares a degree in the raster of the countries
KIND = {"Settlements": "settlement,fortified-settlement,deme-attic,tell,vicus,urban,township,oppidum,settlement-modern-ancient", "Villas and farms": "villa,estate,farm", "Forts and camps": "fort,fort-2,fortlet,hillfort,military-installation-or-camp-temporary,castellum,camp",
        "Rivers and lakes": "river,lake,water-open,spring,wadi,salt-marsh,lagoon", "Peoples": "people", "Road stations": "station,station-2,road-station", "Roads and bridges": "road,bridge,milestone,road-segment", "Temples and sanctuaries": "temple,temple-2,sanctuary,shrine",
        "Tombs and cemeteries": "cemetery,tomb,tumulus,mausoleum,necropolis,pyramid,catacomb", "Islands": "island,archipelago", "Mountains and capes": "mountain,cape,hill,pass,peninsula,plateau,promontory", "Mines and quarries": "mine,mine-2,quarry",
        "Churches": "church,church-2,monastery,basilica-church", "Theatres": "theatre,odeon", "Amphitheatres": "amphitheatre", "Baths": "bath", "Aqueducts and dams": "aqueduct,dam,reservoir,cistern", "Ports": "port,harbor", "Towers and walls": "tower-defensive,city-wall,wall-2,city-gate,tower,wall,tower-small,tower-wall", "Nuraghi": "nuraghe"}
OF = {x: k for k, v in KIND.items() for x in v.split(",")}
SHORTER = {"Amphitheatres": "Arenas", "Villas and farms": "Villas", "Forts and camps": "Forts", "Temples and sanctuaries": "Temples", "Aqueducts and dams": "Aqueducts", "Mines and quarries": "Mines"}
SHORT = {"United Kingdom": "United Kingdom", "Bosnia and Herz.": "Bosnia", "N. Cyprus": "Cyprus", "Turkey": "Turkey"}


def countries(raw=RAW, field="NAME"):
    """The countries of Natural Earth as a raster: number of the country for each square of 1/R degree."""
    z = zipfile.ZipFile(raw / "ne/ne_50m_admin_0_countries.zip")
    dbf, shp = (z.read(next(n for n in z.namelist() if n.endswith(e))) for e in (".dbf", ".shp"))
    n, head, size = struct.unpack("<IHH", dbf[4:12])
    at, off, p = {}, 1, 32
    while dbf[p] != 13:
        name, ln = dbf[p:p + 11].split(b"\0")[0].decode(), dbf[p + 16]
        at[name], off, p = (off, ln), off + ln, p + 32
    names = [dbf[head + i * size + at[field][0]:][:at[field][1]].decode("utf-8").strip("\0 ") for i in range(n)]
    shapes, p = [], 100
    while p < len(shp):
        ln = struct.unpack(">i", shp[p + 4:p + 8])[0] * 2
        b = shp[p + 8:p + 8 + ln]
        x0, y0, x1, y1, parts, pts = struct.unpack("<4d2i", b[4:44])
        idx = list(struct.unpack(f"<{parts}i", b[44:44 + 4 * parts])) + [pts]
        xy = np.frombuffer(b, "<f8", pts * 2, 44 + 4 * parts).reshape(-1, 2)
        shapes.append(((x1 - x0) * (y1 - y0), [xy[a:c] for a, c in zip(idx, idx[1:])]))
        p += 8 + ln
    im = Image.new("I", (360 * R, 180 * R), 0)
    d = ImageDraw.Draw(im)
    for i in sorted(range(n), key=lambda i: -shapes[i][0]):
        for ring in shapes[i][1]:
            d.polygon([((x + 180) * R, (90 - y) * R) for x, y in ring], fill=i + 1)
    return np.array(im), names


def country(grid, names, lon, lat):
    """The country under a point; a point in the sea takes the nearest land within half a degree."""
    c, r = int((lon + 180) * R), int((90 - lat) * R)
    for k in range(0, R // 2 + 1):
        w = grid[max(0, r - k):r + k + 1, max(0, c - k):c + k + 1]
        if w.any():
            v = np.bincount(w[w > 0]).argmax()
            return SHORT.get(names[v - 1], names[v - 1])
    return "At sea"


def main():
    a = pd.read_csv(RAW / "places.csv.gz", low_memory=False)
    grid, names = countries()
    np.save(CLEAN / "_land.npy", grid > 0) if "--land" in sys.argv else None
    a["types"] = a.featureTypes.fillna("").str.split(",").map(lambda x: [i.strip() for i in x if i.strip()])
    a["kinds"] = a.types.map(lambda x: sorted({OF[i] for i in x if i in OF}))
    has = a.reprLat.notna()
    a["Country"] = [country(grid, names, x, y) if h else "Place lost" for x, y, h in zip(a.reprLong, a.reprLat, has)]
    a["Era"] = pd.cut(a.minDate, [-1e8, -331, -31, 299, 1e4], labels=["1 Before 330 BC", "2 From 330 to 30 BC", "3 From 30 BC to AD 300", "4 After AD 300"]).astype(object).fillna("5 No date")
    place = pd.DataFrame({"Part": "A place", "Place": a.title, "Kind": a.kinds.map(lambda k: ", ".join(k) or "Other or not known"), "Country": a.Country, "Era": a.Era, "From_year": a.minDate, "To_year": a.maxDate, "Known": has.map({True: "Place known", False: "Place lost"}), "Places_n": 1, "Lon": a.reprLong.round(3), "Lat": a.reprLat.round(3)})
    e = a[["Country", "kinds"]].assign(lost=~has).explode("kinds").dropna(subset="kinds")
    kind = e.groupby(["kinds", "Country"], as_index=False).agg(Places_n=("lost", "size"), Lost_n=("lost", "sum")).rename(columns={"kinds": "Kind"}).assign(Part="Kind")
    y = np.arange(-990, 700, 25)                  # not on the borders of the periods (-750, -550, -330, -30, 300, 640)
    use = pd.DataFrame({"Part": "Year", "Year_no": y, "Places_n": [int((a.minDate.le(v) & a.maxDate.ge(v)).sum()) for v in y]})
    m = a[has & a.reprLong.between(-11, 62) & a.reprLat.between(21, 60) & a.Era.ne("5 No date") & a.minDate.lt(640) & ~(a.reprLat.lt(31.5) & a.reprLong.lt(9.5))].copy()
    m["cx"], m["cy"] = (m.reprLong / CX).apply(np.floor), (m.reprLat / CY).apply(np.floor)
    g = m.groupby(["cx", "cy"]).Era.agg(["size", lambda s: s.value_counts().sort_index().idxmax()]).reset_index()
    g.columns = ["cx", "cy", "n", "era"]
    stone = pd.DataFrame({"Part": "Stone", "Cell": [f"Stone {i + 1}" for i in range(len(g))], "Cell_lon": ((g.cx + .5) * CX).round(3), "Cell_lat": ((g.cy + .5) * CY).round(3), "Era": g.era, "Places_n": g.n})
    t = pd.concat([place, kind, use, stone])
    t["Kind_short"] = t.Kind.where(t.Part.eq("Kind")).replace(SHORTER)
    for c in ("Place", "Kind", "Kind_short", "Country", "Era", "Known", "Cell"):
        t[c] = t[c].fillna("(all)")
    for c in ("From_year", "To_year", "Year_no", "Places_n", "Lost_n"):
        t[c] = t[c].astype("Int64")
    t.to_csv(CLEAN / "ancient.csv", index=False)
    return a, t


if __name__ == "__main__":
    a, t = main()
    print(len(t), t.Part.value_counts().to_dict())
    s = t[t.Part == "Stone"]
    print(s.Era.value_counts().to_dict(), s.Places_n.sum(), s.Places_n.describe().to_dict())
    k = t[t.Part == "Kind"].groupby("Kind")[["Places_n", "Lost_n"]].sum(); k["share"] = k.Lost_n / k.Places_n
    print(k.sort_values("Places_n", ascending=False).to_string())
    print((a.kinds.map(len) == 0).sum(), a[a.kinds.map(len) == 0].types.explode().value_counts().head(40).to_dict())
    print(a.Country.value_counts().head(32).to_dict()); print(a.Era.value_counts())
    print(t[t.Part == "Year"][["Year_no", "Places_n"]].values.tolist())
    p = t[(t.Part == "Kind")].pivot_table(index="Country", columns="Kind", values="Places_n", aggfunc="sum").fillna(0); q = (p / p.sum() * 100).round(1); print(q.loc[p.sum(axis=1).nlargest(20).index].to_string())
    print(pd.crosstab(a.Country, a.Era, normalize="index").loc[a.Country.value_counts().index[:20]].round(2).to_string())
