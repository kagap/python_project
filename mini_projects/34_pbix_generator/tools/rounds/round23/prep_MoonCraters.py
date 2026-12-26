"""Round 23: the clean table of the craters of the Moon, and the small file from which the style draws the Moon. python -I prep_MoonCraters.py RAW_DIR CLEAN_DIR STYLES_DIR"""
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN, ART = Path(sys.argv[1]) / "MoonCraters", Path(sys.argv[2]), Path(sys.argv[3])
CLASSES = ["1 to 2 km", "2 to 5 km", "5 to 10 km", "10 to 20 km", "20 to 50 km", "50 to 100 km", "100 km and more"]


def dbf(path):
    b = path.read_bytes()
    n, head, size = struct.unpack("<IHH", b[4:12])
    cols, o = [], 32
    while b[o] != 13:
        cols.append((b[o:o + 11].split(b"\0")[0].decode(), b[o + 16]))
        o += 32
    dt = np.dtype([(c, f"S{w}") for c, w in [("deleted", 1)] + cols])
    a = np.frombuffer(b, dtype=dt, count=n, offset=head)
    return pd.DataFrame({c: [v.decode("utf-8").strip() for v in a[c]] for c, _ in cols})


wrap = lambda lon: (lon + 180) % 360 - 180
size = lambda d: pd.cut(d, [0, 2, 5, 10, 20, 50, 100, 1e5], right=False, labels=[f"{i} {c}" for i, c in enumerate(CLASSES, 1)]).astype(str)


def disc(t):
    """Side, and the place on the disc as seen from straight above the middle of that side."""
    lon = wrap(t.Lon)
    t["Side"] = np.where(lon.abs() < 90, "Near side", "Far side")
    a = np.radians(np.where(lon.abs() < 90, lon, wrap(lon - 180)))
    t["Disc_x"], t["Disc_y"] = (np.cos(np.radians(t.Lat)) * np.sin(a)).round(4), np.sin(np.radians(t.Lat)).round(4)
    return t


c = pd.read_csv(RAW / "lunar_crater_database_robbins_2018_bundle/data/lunar_crater_database_robbins_2018.csv", usecols=["CRATER_ID", "LAT_CIRC_IMG", "LON_CIRC_IMG", "DIAM_CIRC_IMG"])
c.columns = ["Crater_id", "Lat", "Lon", "Diameter_km"]
c["Lon"] = wrap(c.Lon)
c = disc(c)
g = dbf(RAW / "MOON_nomenclature_center_pts.dbf")
g = g[g.type.isin(["Crater, craters", "Satellite Feature"])]
g = g.assign(Lat=g.center_lat.astype(float), Lon=wrap(g.center_lon.astype(float)), Diameter_km=g.diameter.astype(float))

# big craters: one row each, with the official name when a named crater lies on the same place with the same size
b = c[c.Diameter_km >= 20].copy()
vec = lambda t: np.c_[np.cos(np.radians(t.Lat)) * np.cos(np.radians(t.Lon)), np.cos(np.radians(t.Lat)) * np.sin(np.radians(t.Lon)), np.sin(np.radians(t.Lat))]
km = np.arccos(np.clip(vec(b) @ vec(g).T, -1, 1)) * 1737.4
D, d = b.Diameter_km.to_numpy()[:, None], g.Diameter_km.to_numpy()[None]
ok = (km < 0.25 * D) & (np.abs(d - D) < 0.25 * D)
score = np.where(ok, km / D + np.abs(d - D) / D, 9)
i = score.argmin(1)
b["Crater"] = np.where(score.min(1) < 9, g.clean_name.to_numpy()[i], "(no name matched)")
b.loc[b.Crater.ne("(no name matched)") & b.assign(s=score.min(1)).sort_values("s").duplicated("Crater").reindex(b.index), "Crater"] = "(no name matched)"
b["Part"] = "Big crater"
# all craters, counted by side, size and strip of longitude
n = c.assign(Size=size(c.Diameter_km), Strip_no=(c.Lon // 10 * 10 + 5).clip(-175, 175)).groupby(["Side", "Size", "Strip_no"], as_index=False).size().rename(columns={"size": "Craters_n"}).assign(Part="Count")
n["Strip"] = n.Strip_no.map(lambda v: f"{int((v + 175) / 10) + 1:02d} | {abs(int(v))}" + ("W" if v < 0 else "E"))
# depths and ages of the LPI list
x = pd.read_excel(RAW / "lpi.xls", sheet_name="Database")
x = x.rename(columns={q: str(q).strip() for q in x.columns})
col = lambda k: x[next(q for q in x.columns if q.startswith(k))]
v = pd.DataFrame({"Crater": col("1. ").astype(str).str.strip(), "Diameter_km": pd.to_numeric(col("2. "), errors="coerce"), "Lat": pd.to_numeric(col("3. "), errors="coerce"), "Lon": pd.to_numeric(col("5. "), errors="coerce"), "Depth_km": pd.to_numeric(col("12. "), errors="coerce"), "Age": col("51. ").astype(str).str.strip()})
v["Lon"] = wrap(v.Lon)
v = disc(v)
depth = v[v.Depth_km.gt(0) & v.Diameter_km.ge(1)].assign(Part="Depth", Age="(all)")
depth["Depth_share"] = depth.Depth_km / depth.Diameter_km
bad = depth.Depth_share.gt(0.3)
print("depth", len(v[v.Depth_km.notna()]), len(depth), "over 0.3:", depth[bad][["Crater", "Diameter_km", "Depth_km"]].values.tolist())
depth = depth[~bad]
AGE = {"pre-Nectarian": "1 Pre-Nectarian", "Nectarian": "2 Nectarian", "Lower Imbrian": "3 Lower Imbrian", "Upper Imbrian": "4 Upper Imbrian", "Eratosthenian": "5 Eratosthenian", "Copernican": "6 Copernican"}
age = v[v.Age.isin(AGE) & v.Lat.notna()].assign(Part="Age", Depth_km=np.nan)
print("ages without a place", (v.Age.isin(AGE) & v.Lat.isna()).sum())
age["Age"] = age.Age.map(AGE)
# official names of craters
o = disc(g[g.type.eq("Crater, craters")].copy())
name = pd.DataFrame({"Part": "Name", "Crater": o.clean_name, "Diameter_km": o.Diameter_km, "Lat": o.Lat, "Lon": o.Lon, "Side": o.Side, "Year_no": o.approvaldt.str[:4].astype("Int64"), "Named_after": o.ethnicity.replace({"The Netherlands (Dutch)": "Netherlands", "": "(not given)"}), "Continent": o.continent.replace("", "(not given)")})
name["Decade"] = (name.Year_no // 10 * 10).astype(str) + "s"
t = pd.concat([b, n, depth, age, name])
t["Size"] = t.Size.fillna(size(t.Diameter_km))
for q in ("Crater_id", "Crater", "Strip", "Age", "Named_after", "Continent", "Decade"):
    t[q] = t[q].fillna("(all)")
t["Point"] = t.Crater_id.where(t.Part.eq("Big crater"), t.Crater)
for q in ("Lat", "Lon", "Diameter_km", "Depth_share"):
    t[q] = t[q].astype(float).round(4)
for q in ("Craters_n", "Year_no", "Strip_no"):
    t[q] = t[q].astype("Int64")
t.to_csv(CLEAN / "craters.csv", index=False)
# the picture: craters of 8 km and more, and a grid of how many craters of 1 km and more lie in a square of 2 degrees
p = c[c.Diameter_km >= 8].sort_values("Diameter_km", ascending=False)
grid = np.histogram2d(c.Lat, c.Lon, bins=[90, 180], range=[[-90, 90], [-180, 180]])[0]
grid = grid / np.cos(np.radians(np.arange(-89, 90, 2)))[:, None]
body = np.c_[(p.Lat * 300).round(), (p.Lon * 180).round(), (p.Diameter_km * 10).round().clip(upper=32000)].astype("<i2").tobytes()
(ART / "silver_moon.dat").write_bytes(zlib.compress(struct.pack("<I", len(p)) + body + np.clip(grid, 0, 65535).astype("<u2").tobytes(), 9))
print("art", len(p), (ART / "silver_moon.dat").stat().st_size)

print(len(t), t.Part.value_counts().to_dict(), "named big", b.Crater.ne("(no name matched)").sum())
print(n.pivot_table(index="Size", columns="Side", values="Craters_n", aggfunc="sum", margins=True))
s = n[n.Size.str[0].astype(int) >= 3].groupby("Strip").Craters_n.sum(); print(s.to_dict())
print(t[t.Part.eq("Depth")].groupby("Size").Depth_share.agg(["median", "size"])); print(age.groupby(["Age", "Side"]).size().unstack(), len(age))
print(name.groupby(["Decade", "Side"]).size().unstack(), name.groupby("Side").size(), name.Named_after.value_counts().head(14))
