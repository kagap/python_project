"""Round 21: solar eclipses -1999 to +3000: labels, eras, seasons, the country under the greatest eclipse and dots for the coasts. python -I prep_SolarEclipses.py RAW OUT"""
import struct
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, OUT = Path(sys.argv[1]) / "SolarEclipses", Path(sys.argv[2])
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def shapes(name):
    """The rings (lists of points) and the fields of every record of a zipped shapefile."""
    z = zipfile.ZipFile(RAW / (name + ".zip"))
    b, f = z.read(name + ".shp"), z.read(name + ".dbf")
    out, i = [], 100
    while i < len(b):
        n = struct.unpack(">i", b[i + 4:i + 8])[0] * 2
        r = b[i + 8:i + 8 + n]
        parts, pts = struct.unpack("<ii", r[36:44])
        st = list(struct.unpack(f"<{parts}i", r[44:44 + 4 * parts])) + [pts]
        xy = struct.unpack(f"<{2 * pts}d", r[44 + 4 * parts:44 + 4 * parts + 16 * pts])
        out.append([list(zip(xy[2 * a:2 * e:2], xy[2 * a + 1:2 * e:2])) for a, e in zip(st, st[1:])])
        i += 8 + n
    rows, head, size = struct.unpack("<IHH", f[4:12])
    cols, p = [], 1
    for k in range(32, head - 1, 32):
        cols.append((f[k:k + 11].split(b"\0")[0].decode(), p, f[k + 16]))
        p += f[k + 16]
    return [(s, {c: f[head + j * size + a:head + j * size + a + w].decode("utf-8", "replace").strip("\0 ") for c, a, w in cols}) for j, s in enumerate(out)]


LAND = [(c["NAME_LONG"], [(r, min(x for x, _ in r), max(x for x, _ in r), min(y for _, y in r), max(y for _, y in r)) for r in rings]) for rings, c in shapes("ne_50m_admin_0_countries")]


def country(x, y):
    for n, rings in LAND:
        inside = False
        for r, x0, x1, y0, y1 in rings:
            if x0 <= x <= x1 and y0 <= y <= y1:
                for (a, b), (c, d) in zip(r, r[1:]):
                    if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
                        inside = not inside
        if inside:
            return {"Russian Federation": "Russia"}.get(n, n)
    return "Open sea"


def gregorian(j):
    """Year, month and day of the Gregorian calendar for a Julian day, also before 1582 (Meeus)."""
    z = int(j + 0.5)
    a = int((z - 1867216.25) // 36524.25)
    b = z + 1 + a - a // 4 + 1524
    c = int((b - 122.1) // 365.25)
    d = int(365.25 * c // 1)
    e = int((b - d) // 30.6001)
    m = e - 1 if e < 14 else e - 13
    return m


d = pd.read_csv(RAW / "eclipse_besselian_from_mysqldump2.csv", encoding="latin1", keep_default_na=False)
t = pd.DataFrame({"Part": "Eclipse", "Year_no": d.year})
bce = lambda y: f"{1 - y} BCE" if y <= 0 else str(y)
t["Eclipse"] = [f"{a} {MON[m - 1]} {bce(y)}" for y, m, a in zip(d.year, d.month, d.day)]
t["Kind"] = d.eclipse_type.str[0].map({"T": "1 Total", "A": "2 Annular", "H": "3 Hybrid", "P": "4 Partial"})
t["Millennium"] = pd.cut(d.year, [-2000, -1000, 0, 1000, 2000, 3000], labels=["1 2000 to 1001 BCE", "2 1000 to 1 BCE", "3 Years 1 to 1000", "4 Years 1001 to 2000", "5 Years 2001 to 3000"]).astype(str)
t["Century"] = (d.year - 1) // 100 * 100
t["Decade"] = (d.year // 10 * 10).where(d.year >= 1900).astype("Int64")
g = [gregorian(j) for j in d.julian_date.astype(float)]
new = d.year > 1582
assert (pd.Series(g)[new] == d.month[new]).mean() > 0.999
t["Month_name"] = [f"{m:02d} {MON[m - 1]}" for m in g]
t["Season"] = [("1 December to February", "2 March to May", "3 June to August", "4 September to November")[m % 12 // 3] for m in g]
t["Year_count"] = d.groupby("year").year.transform("size").map(lambda n: f"{n} eclipses")
t["Minutes"] = (d.duration_secs.replace("", None).astype(float) / 60).round(4).where(d.NCN.eq(0))                    # the axis of the shadow meets the Earth
t["Duration"] = d.central_duration.where(d.NCN.eq(0), "").map(lambda s: f"{int(s[:2])} min {s[3:5]} s" if s else "No central line")
t["Duration_band"] = pd.cut(t.Minutes, [-1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13], right=False, labels=[f"{i:02d} to {i + 1:02d}" for i in range(10)] + ["10 to 13"]).astype(object).fillna("No central line")
t["Size_ratio"] = d.magnitude.where(d.eclipse_type.str[0].ne("P")).round(4)
t["Path_km"] = d.path_width.replace("", None).astype(float).where(t.Kind.str[0].ne("4"))
t["Lon"], t["Lat"] = d.lng_dd_ge.round(2), d.lat_dd_ge.round(2)
band = ["1 Arctic, over 66 N", "2 North, 23 to 66 N", "3 Tropics", "4 South, 23 to 66 S", "5 Antarctic, over 66 S"]
t["Zone"] = pd.cut(-d.lat_dd_ge, [-91, -66.5, -23.5, 23.5, 66.5, 91], labels=band).astype(str)
t["Saros"], t["Saros_place"], t["Saros_length"] = d.saros, d.nSeq + 1, d.nSer
q = d.groupby("saros")
live = {s for s, x in q if x.year.min() <= 2026 <= x.year.max()}
t["Saros_now"] = d.saros.map(lambda s: "Running in 2026" if s in live else "Another series")
t["Saros_name"] = "Saros " + d.saros.astype(str)
core = t.Kind.str[0].ne("4")
t["Country"] = [country(x, y) if k else "Partial eclipse" for x, y, k in zip(d.lng_dd_ge, d.lat_dd_ge, core)]
t["N"], t["Catalogue_no"] = 1, d.cat_no.astype(float).astype(int)
t["Map_dot"] = ["Yes" if k == "1 Total" and y >= 1 else "No" for k, y in zip(t.Kind, t.Year_no)]
t["Dot_duration"] = ["Yes" if m == m and y > 1000 else "No" for m, y in zip(t.Minutes, t.Year_no)]
dots, step = {}, 3.0                                              # the coasts as a row of dots, not closer than three degrees
for rings, _ in shapes("ne_110m_coastline"):
    for r in rings:
        for (a, b), (c, e) in zip(r, r[1:]):
            n = int(max(abs(c - a), abs(e - b)) // 0.5) + 1
            for i in range(n):
                x, y = a + (c - a) * i / n, b + (e - b) * i / n
                dots.setdefault((round(x / step), round(y / step)), (round(x, 2), round(y, 2)))
coast = pd.DataFrame([dict(Part="Outline of the map", Eclipse=f"Outline {i + 1}", Season="5 Coast line", Map_dot="Yes", Lon=x, Lat=y) for i, (x, y) in enumerate(dots.values())])
t = pd.concat([t, coast])
for c in t.select_dtypes(["object", "string"]).columns:
    t[c] = t[c].fillna("Outline of the map")
for c in ("Year_no", "Century", "Saros", "Saros_place", "Saros_length", "N", "Decade", "Catalogue_no"):
    t[c] = t[c].astype("Int64")
t.to_csv(OUT / "eclipses.csv", index=False, encoding="utf-8", lineterminator="\n")
if __name__ == "__main__":
    e = t[t.Part == "Eclipse"]
    print(t.shape, len(coast), "map", (t.Map_dot == "Yes").sum(), "saros now", len(live), min(live), max(live), (e.Saros_now == "Running in 2026").sum(), e[e.Saros_now == "Running in 2026"].Year_no.agg(["min", "max"]).tolist())
    m = e[e.Year_no.between(1601, 3000)]
    print(pd.crosstab(m.Month_name, m.Kind, normalize="index").round(3).to_string())
    k = e[e.Map_dot == "Yes"]
    print(pd.crosstab(k.Zone, k.Season).to_string(), (k.Lat > 0).mean(), (e[e.Kind == "2 Annular"].Lat > 0).mean(), (e[e.Kind == "1 Total"].Lat > 0).mean())
    print(e.drop_duplicates("Year_no").Year_count.value_counts().to_dict())
    print(pd.crosstab(e.Duration_band, e.Kind).to_string())
    w = e[e.Kind.eq("1 Total")]
    print(w[w.Year_no.between(1950, 2300) & (w.Minutes >= 6.5)][["Eclipse", "Duration", "Country"]].to_string())
    print(w.groupby("Century").Minutes.max().round(2).to_dict())
    print(e[e.Year_no.between(2027, 2050) & e.Kind.ne("4 Partial")][["Eclipse", "Kind", "Duration", "Path_km", "Country", "Lat", "Lon"]].to_string())
    print(e[e.Year_no.between(2001, 2100) & core].Country.value_counts().head(25).to_dict())
    print(e[core].Country.value_counts().head(20).to_dict(), e[core].Country.eq("Open sea").mean())
    print(e.drop_duplicates("Saros").Saros_length.value_counts().sort_index().to_dict())
    print(e[(e.Saros_length > 82) | (e.Saros_length < 70)].groupby("Saros").agg(a=("Saros_length", "first"), y=("Year_no", "min"), z=("Year_no", "max"), n=("N", "sum")).to_string())
