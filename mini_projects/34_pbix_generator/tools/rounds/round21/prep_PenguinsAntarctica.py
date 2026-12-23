"""Round 21: the clean table of the penguins of Antarctica. python -I prep_PenguinsAntarctica.py RAW_DIR CLEAN_DIR"""
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "PenguinsAntarctica", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / n, sep="\t", keep_default_na=False, dtype=str, quoting=3)
SP = {"adelie penguin": "Adélie", "chinstrap penguin": "Chinstrap", "gentoo penguin": "Gentoo", "emperor penguin": "Emperor", "macaroni penguin": "Macaroni", "king penguin": "King"}
AREA = {**dict.fromkeys(["Central-west Antarctic Peninsula", "Northeast Antarctic Peninsula", "Southwest Antarctic Peninsula", "Northwest Antarctic Peninsula", "Palmer Land"], "Antarctic Peninsula"),
        **dict.fromkeys(["South Shetland Islands", "South Orkney Islands", "Elephant Island"], "Islands off the Peninsula"), "Victoria Land": "Ross Sea (Victoria Land)",
        **dict.fromkeys(["Queen Maud Land", "Wilkes Land", "Mac. Robertson Land", "Adelie Land", "Princess Elizabeth Land", "Enderby Land", "Queen Mary Land", "Coats Land", "Kemp Land", "Queen Elizabeth Land"], "East Antarctica"), **dict.fromkeys(["Marie Byrd Land", "Ellsworth Land"], "West Antarctica")}
METHOD = [("satellite", "Satellite"), ("UAV", "Drone"), ("aerial photographs", "Aircraft"), ("aircraft", "Aircraft"), ("vessel", "Ship"), ("ground-based photographs", "Photo from the ground"), ("unknown", "Not known"), ("on the ground", "On the ground")]
ACC = {"1": "1 Most exact", "2": "2 Good", "3": "3 Fair", "4": "4 Rough", "5": "5 Order of magnitude"}          # the source gives 1 to 5; the words for 2 to 4 are ours
MON = "5 Jan,6 Feb,7 Mar,,,,1 Jul to Sep,1 Jul to Sep,1 Jul to Sep,2 Oct,3 Nov,4 Dec".split(",")

d = read("occurrence.txt").merge(read("event.txt"), on="eventID").merge(read("extendedmeasurementorfact.txt")[["occurrenceID", "measurementAccuracy"]], on="occurrenceID", how="left")
d["q"], d["mo"] = pd.to_numeric(d.organismQuantity, errors="coerce"), pd.to_numeric(d.month, errors="coerce")
d["Season_start"] = (pd.to_numeric(d.year) - d.mo.le(6)).astype(int)                      # the season runs over the new year: January 2015 belongs to the season that began in 2014
d["Species"], d["Region"], d["Colony"] = d.vernacularName.map(SP), d.higherGeography, d.locality
d["Area"] = d.Region.map(AREA)
assert d.Area.notna().all() and d.Species.notna().all()
d["Kind"] = np.select([d.organismQuantityType.eq("nests"), d.lifeStage.eq("chick")], ["Nests", "Chicks"], "Adults")
d["Method"] = d.samplingProtocol.map(lambda s: next(v for k, v in METHOD if k in s.replace("during", "")))
d["acc"] = pd.to_numeric(d.measurementAccuracy)
d["Accuracy"] = d.measurementAccuracy.map(ACC).fillna("Not given")
d["Lon"], d["Lat"] = d.decimalLongitude.astype(float), d.decimalLatitude.astype(float)


def polar(lon, lat):
    r = 111.195 * (90 + np.asarray(lat, float))                                            # kilometres from the South Pole along the meridian
    a = np.radians(np.asarray(lon, float))
    return (r * np.sin(a)).round(1), (r * np.cos(a)).round(1)


cnt = d.assign(Part="All counts", Number=d.q, Decade=np.where(d.Season_start < 1980, "1970s or earlier", (d.Season_start // 10 * 10).astype(str) + "s"), Month_counted=d.mo.map(lambda m: MON[int(m) - 1] if m == m else "Not given"))
cnt = cnt[["Part", "Species", "Region", "Area", "Colony", "Season_start", "Decade", "Kind", "Method", "Accuracy", "Month_counted", "Number"]]

seen = d[d.occurrenceStatus.eq("present")]                                                    # colonies where the species was found at least once
col = seen.groupby(["Region", "Area", "Colony"]).agg(Lon=("Lon", "first"), Lat=("Lat", "first"), n=("Species", "nunique"), one=("Species", "first")).reset_index()
col["Who"] = np.where(col.n > 1, "Two species or more", col.one)
col["X"], col["Y"] = polar(col.Lon, col.Lat)
site = col.assign(Part="Site", Cell=col.Colony)[["Part", "Region", "Area", "Colony", "Cell", "Who", "Lon", "Lat", "X", "Y"]]
pair = seen.drop_duplicates(["Species", "Colony"]).assign(Part="Colony")[["Part", "Species", "Region", "Area", "Colony"]]

n = d[d.Kind.eq("Nests") & d.q.notna()].copy()                                                 # one number for a colony, species and season: the most exact count, the median if there are several
key = ["Species", "Region", "Area", "Colony", "Season_start"]
n = n[n.acc.eq(n.groupby(key).acc.transform("min"))]
s = n.groupby(key).agg(Nests_n=("q", "median"), acc=("acc", "min")).reset_index()
ser = s.assign(Part="Series")[["Part", *key, "Nests_n"]]
o = []
for k, x in s[s.acc.lt(5)].groupby(key[:4]):
    x = x.sort_values("Season_start")
    a, z = x.head(3).Nests_n.mean(), x.tail(3).Nests_n.mean()
    if len(x) >= 8 and x.Season_start.max() - x.Season_start.min() >= 15 and max(a, z) >= 100 and a > 0:
        o.append((*k, len(x), x.Season_start.min(), x.Season_start.max(), a, z, z / a - 1))
tr = pd.DataFrame(o, columns=[*key[:4], "Seasons_n", "First_season", "Last_season", "Before_n", "After_n", "Change_n"])
tr["Trend"] = pd.cut(tr.Change_n, [-2, -0.5, -0.1, 0.1, 1, 1e9], labels=["1 Lost more than half", "2 Fell 10 to 50%", "3 Changed under 10%", "4 Grew 10 to 100%", "5 More than doubled"]).astype(str)
tr["Part"], tr["Colony_species"] = "Trend", tr.Colony.str.replace(r" \(.*\)", "", regex=True).where(~tr.Colony.str.contains("Crozier"), tr.Colony) + ", " + tr.Species
last = s.sort_values("Season_start").groupby(key[:4]).tail(1)
last = last.assign(Part="Latest", Latest_n=last.Nests_n, Latest_season=last.Season_start, Accuracy=last.acc.astype(int).astype(str).map(ACC))[["Part", *key[:4], "Latest_n", "Latest_season", "Accuracy"]]

b = (RAW / "coast.shp").read_bytes()                                                            # the coast: a shapefile of lines, read by hand
i, pts = 100, []
while i < len(b):
    size = struct.unpack(">i", b[i + 4:i + 8])[0] * 2
    r = b[i + 8:i + 8 + size]
    if struct.unpack("<i", r[:4])[0] in (3, 13):
        parts, num = struct.unpack("<2i", r[36:44])
        st = [*struct.unpack(f"<{parts}i", r[44:44 + 4 * parts]), num]
        q = np.frombuffer(r, "<f8", num * 2, 44 + 4 * parts).reshape(-1, 2)
        for u, v in zip(st, st[1:]):
            p = q[u:v]
            if p[:, 1].min() > -90 and p[:, 1].max() < -59.9:
                for g, h in zip(p, p[1:]):                                                     # points between the corners, at most 0.2 degrees apart
                    m = max(1, int(np.hypot((h[0] - g[0]) * np.cos(np.radians(g[1])), h[1] - g[1]) / 0.1))
                    if abs(h[0] - g[0]) < 5:
                        pts += [tuple(g + (h - g) * w / m) for w in range(m)]
    i += 8 + size
c = pd.DataFrame(pts, columns=["Lon", "Lat"])
c["X"], c["Y"] = polar(c.Lon, c.Lat)
far = c.groupby([c.X // 45, c.Y // 45], as_index=False).first().assign(Part="Coast")
near = c[c.Lon.between(-70, -43) & c.Lat.between(-69.2, -60)]
near = near.groupby([near.Lon // 0.16, near.Lat // 0.08], as_index=False).first().assign(Part="Coast near")
coast = pd.concat([far, near])
coast["Who"], coast["Cell"] = "(Coast)", [f"c{i}" for i in range(len(coast))]

t = pd.concat([cnt, site, pair, ser, tr, last, coast])
for k in ("Species", "Region", "Area", "Colony", "Decade", "Kind", "Method", "Accuracy", "Month_counted", "Who", "Trend", "Colony_species"):
    t[k] = t[k].fillna("(all)")
t["Cell"] = t.Cell.fillna("")
for k in ("Season_start", "Seasons_n", "First_season", "Last_season", "Latest_season"):
    t[k] = t[k].astype("Int64")
t = t[["Part", "Species", "Region", "Area", "Colony", "Season_start", "Decade", "Kind", "Method", "Accuracy", "Month_counted", "Number", "Nests_n", "Latest_n", "Latest_season", "Seasons_n", "First_season", "Last_season", "Before_n", "After_n", "Change_n", "Trend", "Colony_species", "Who", "Cell", "Lon", "Lat", "X", "Y"]]
t.to_csv(CLEAN / "penguins.csv", index=False)
if __name__ == "__main__":
    pd.set_option("display.width", 250)
    print(t.Part.value_counts().to_dict(), site.Who.value_counts().to_dict(), pair.Species.value_counts().to_dict())
    print(pd.crosstab([tr.Species, tr.Area], tr.Trend)); print(tr.groupby(["Species", "Area"]).Change_n.agg(["size", "median"]).round(2))
    print(tr.sort_values("Change_n")[["Colony_species", "Seasons_n", "First_season", "Last_season", "Before_n", "After_n", "Change_n"]].round(2).to_string())
    print(last.sort_values("Latest_n", ascending=False).head(20).to_string()); print(pd.crosstab(cnt.Decade, cnt.Method).to_string()); print(cnt.Month_counted.value_counts()); print(pd.crosstab(pair.Species, pair.Area))
    print(site[["X", "Y"]].describe())
