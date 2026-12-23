"""Round 21: the clean table of the bike share in Jersey City and Hoboken: only sums, never a single trip. python -I prep_JerseyCityBikes.py RAW_DIR CLEAN_DIR"""
import sys
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "JerseyCityBikes", Path(sys.argv[2])
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
BANDS = ["1 Under 5 minutes", "2 5 to 10", "3 10 to 20", "4 20 to 45", "5 45 or more"]
SHORT = {"Hoboken Terminal - Hudson St & Hudson Pl": "Hoboken Terminal, Hudson St", "Hoboken Terminal - River St & Hudson Pl": "Hoboken Terminal, River St", "City Hall - Washington St & 1 St": "Hoboken City Hall", "14 St Ferry - 14 St & Shipyard Ln": "14 St Ferry", "South Waterfront Walkway - Sinatra Dr & 1 St": "South Waterfront Walkway",
         "Columbus Park - Clinton St & 9 St": "Columbus Park", "Southwest Park - Jackson St & Observer Hwy": "Southwest Park", "9 St HBLR - Jackson St & 8 St": "9 St Light Rail", "Church Sq Park - 5 St & Park Ave": "Church Square Park", "Mama Johnson Field - 4 St & Jackson St": "Mama Johnson Field", "Stevens - River Ter & 6 St": "Stevens, River Terrace",
         "Hudson Pl & Hoboken Terminal": "Hoboken Terminal, Hudson Pl", "City Hall": "Jersey City City Hall", "JC Medical Center": "Medical Center"}


def one(f):
    z = zipfile.ZipFile(f)
    d = pd.read_csv(z.open([n for n in z.namelist() if n.lower().endswith(".csv") and "MACOSX" not in n][0]), dtype=str, keep_default_na=False)
    d.columns = [c.strip().lower().replace(" ", "").replace("_", "") for c in d.columns]
    d = d.rename(columns={"starttime": "startedat", "stoptime": "endedat", "startstationlatitude": "startlat", "startstationlongitude": "startlng", "endstationlatitude": "endlat", "endstationlongitude": "endlng", "usertype": "membercasual"})
    for c in ("rideid", "rideabletype"):
        d[c] = d.get(c, "")
    o = d[["rideid", "rideabletype", "startstationname", "startstationid", "endstationname", "endstationid", "membercasual"]].set_axis(["id", "kind", "s", "si", "e", "ei", "user"], axis=1)
    o["a"], o["b"] = pd.to_datetime(d.startedat, format="mixed"), pd.to_datetime(d.endedat, format="mixed")
    for k, c in (("la1", "startlat"), ("lo1", "startlng"), ("la2", "endlat"), ("lo2", "endlng")):
        o[k] = pd.to_numeric(d[c], errors="coerce")
    return o


def main():
    with ProcessPoolExecutor(8) as ex:
        d = pd.concat(ex.map(one, sorted(RAW.glob("*.zip"))), ignore_index=True)
    n0 = len(d)
    old = d.id.eq("")
    d = pd.concat([d[old].drop_duplicates(["a", "b", "si", "ei", "user"]), d[~old].drop_duplicates("id")])
    n1 = len(d)
    d["min"] = (d.b - d.a).dt.total_seconds() / 60
    d = d[d["min"] >= 1]
    n2 = len(d)
    hob = d.si.str.startswith("HB")
    new = d.a >= "2021-06-01"
    d = d[~new | hob | d.si.str.startswith("JC")]                        # a few starts in New York or without a station
    print("rows", n0, "after doubles", n1, "after under a minute", n2, "after foreign starts", len(d))
    d["City"] = np.where(d.si.str.startswith("HB"), "Hoboken", "Jersey City")
    d["Rider"] = np.where(d.user.str.lower().isin(["member", "subscriber"]), "Members", "Casual riders")
    d["Bike"] = np.where(d.a.dt.year < 2024, "Not known before 2024", d.kind.map({"electric_bike": "Electric", "classic_bike": "Classic"}).fillna("?"))
    d["y"], d["h"], d["wd"], d["date"] = d.a.dt.year, d.a.dt.hour, d.a.dt.dayofweek, d.a.dt.normalize()
    r = 111.2 * np.hypot(d.la2 - d.la1, (d.lo2 - d.lo1) * np.cos(np.radians(40.73)))
    d["km"] = r.where(d.la2.gt(40) & d.lo2.lt(-70))
    d["Trip_length"] = pd.cut(d["min"], [0, 5, 10, 20, 45, 1e9], right=False, labels=BANDS).astype(str)
    out = []
    g = d.groupby(["date", "City", "Rider", "Bike", "Trip_length"]).size().reset_index(name="Trips_n")
    out.append(pd.DataFrame({"Part": "Day", "Date": g.date.dt.strftime("%Y-%m-%d"), "Year_no": g.date.dt.year, "Month_name": g.date.dt.month.map(lambda m: MON[m - 1]), "Weekday": g.date.dt.dayofweek.map(DAYS.__getitem__), **{c: g[c] for c in ("City", "Rider", "Bike", "Trip_length", "Trips_n")}}))
    # the clock: trips in an average hour
    for name, a, b in (("2019, before the pandemic", "2019-01-01", "2020-01-01"), ("2020, April to December", "2020-04-01", "2021-01-01"), ("2024 to 2026", "2024-01-01", "2026-12-01")):
        q = d[(d.a >= a) & (d.a < b)]
        cnt = pd.Series(pd.date_range(a, b, inclusive="left").dayofweek).value_counts()
        g = q.groupby(["wd", "h", "Rider"]).size().reset_index(name="n")
        out.append(pd.DataFrame({"Part": "Clock", "Period": name, "Weekday": g.wd.map(DAYS.__getitem__), "Hour_no": g.h, "Rider": g.Rider, "Trips_avg": (g.n / g.wd.map(cnt)).round(4)}))
    # typical trips, medians made here
    typ = []
    for lab, q in [(str(y), v) for y, v in d.groupby("y")]:
        typ.append(("Typical year", {"Year_no": int(lab)}, q))
    w = d[d.y >= 2024]
    typ += [("Typical bike", {"Bike": k}, v) for k, v in w.groupby("Bike")] + [("Typical rider", {"Rider": k}, v) for k, v in w.groupby("Rider")]
    f = lambda q: {"Minutes_mid": round(q["min"].median(), 2), "Km_mid": round(q.km.median(), 3), "Speed_mid": round((q.km / (q["min"] / 60))[(q.km > .3) & (q["min"] < 120)].median(), 2), "Round_share": round(q.si.eq(q.ei).mean(), 5), "Trips_n": len(q)}
    out.append(pd.DataFrame([{"Part": p, **k, **f(q)} for p, k, q in typ]))
    # stations since 2024, one row for an id with its newest name
    e = d[d.ei.str.match("^(JC|HB)")]
    name = pd.concat([d.loc[new, ["a", "si", "s"]].set_axis(["a", "i", "n"], axis=1), e.loc[:, ["a", "ei", "e"]].set_axis(["a", "i", "n"], axis=1)]).sort_values("a").groupby("i").n.last()
    dup = name[name.duplicated(keep=False)]
    print("same name", dup.to_dict())
    name = name.map(lambda v: SHORT.get(v, v))
    pos = d[d.y >= 2024].groupby("si")[["la1", "lo1"]].median()
    city = lambda i: "Hoboken" if i.startswith("HB") else "Jersey City"
    w = d[d.y >= 2024]
    x = w[w.ei.str.match("^(JC|HB)")]
    am = lambda q, c: q[(q.wd < 5) & q.h.between(6, 9)].groupby(c).size()
    pm = lambda q, c: q[(q.wd < 5) & q.h.between(16, 19)].groupby(c).size()
    st = pd.DataFrame({"Trips_n": w.groupby("si").size(), "Electric_n": w[w.Bike == "Electric"].groupby("si").size(), "Member_n": w[w.Rider == "Members"].groupby("si").size(), "Ends_n": x.groupby("ei").size(), "Am_out": am(x, "si"), "Am_in": am(x, "ei"), "Pm_out": pm(x, "si"), "Pm_in": pm(x, "ei"), "Lat": pos.la1, "Lon": pos.lo1})
    st = st[st.Trips_n.notna()].fillna(0)
    first = d.loc[new].groupby("si").a.min()
    st["Opened"] = np.where(st.index.map(first) >= pd.Timestamp("2025-08-01"), "Since August 2025", "Before August 2025")
    st = st.reset_index(names="i").assign(Part="Station", Station=lambda q: q.i.map(name), City=lambda q: q.i.map(city)).drop(columns="i")
    out.append(st)
    # arrivals and departures by hour next to the trains
    trains = {"JC115": "Grove St PATH", "JC066": "Newport PATH", "HB101": "Hoboken Terminal, Hudson St", "JC009": "Hamilton Park"}
    wk = x[x.wd < 5]
    nd = len(pd.bdate_range("2024-01-01", "2026-11-30"))
    for c, lab in (("si", "Bikes taken"), ("ei", "Bikes returned")):
        t = wk if c == "si" else wk.assign(h=wk.b.dt.hour)
        g = t[t[c].isin(trains)].groupby([c, "h"]).size().reset_index(name="n")
        out.append(pd.DataFrame({"Part": "Tide", "Station": g[c].map(trains), "Hour_no": g.h, "Way": lab, "Trips_avg": (g.n / nd).round(4)}))
    # the links between two stations, both ways
    p = x[x.si != x.ei].groupby(["si", "ei"]).size()
    a = p.reset_index(name="there")
    a["back"] = [p.get((j, i), 0) for i, j in zip(a.si, a.ei)]
    a = a[(a.there > a.back) | (a.there.eq(a.back) & (a.si < a.ei))]
    a["all"] = a.there + a.back
    a = a.sort_values("all", ascending=False)
    b = a[a["all"] >= 1000]
    out.append(pd.DataFrame({"Part": "Link", "Link": b.si.map(name) + " to " + b.ei.map(name), "City": np.where(b.si.map(city) == b.ei.map(city), b.si.map(city), "Between the two cities"), "There_n": b.there, "Back_n": b.back, "Trips_n": b["all"]}))
    print("links of 1,000 or more", len(b))
    # the web: the top 200 links drawn as dots on straight lines, the strongest on top
    top = a.head(200)
    kind = pd.cut(top["all"], [0, 5000, 8000, 12000, 1e9], right=False, labels=["1 Under 5,000 trips", "2 5,000 to 8,000", "3 8,000 to 12,000", "4 12,000 or more"]).astype(str)
    dots = {}
    k = np.cos(np.radians(40.73))
    for (i, j), c, n in zip(zip(top.si, top.ei), kind, top["all"]):
        (y1, x1), (y2, x2) = pos.loc[i], pos.loc[j]
        m = max(2, int(np.hypot((x2 - x1) * k, y2 - y1) / .00058))
        for t in np.linspace(0, 1, m + 1):
            key = (round((y1 + (y2 - y1) * t) / .0004), round((x1 + (x2 - x1) * t) / .0005))
            dots.setdefault(key, (y1 + (y2 - y1) * t, x1 + (x2 - x1) * t, c, f"{name[i]} and {name[j]}", n))
    v = pd.DataFrame(dots.values(), columns=["Lat", "Lon", "Link_band", "Link", "Trips_n"])
    v["Cell"] = [f"dot {i}" for i in range(len(v))]
    sd = st.assign(Link_band="5 Station", Link=st.Station, Cell="station " + st.Station)[["Lat", "Lon", "Link_band", "Link", "Trips_n", "Cell"]]
    print("dots", len(v), top["all"].min(), pd.Series(kind).value_counts().to_dict())
    out.append(pd.concat([v, sd]).assign(Part="Web").round({"Lat": 5, "Lon": 5}))
    # how many names of stations gave a trip in a year (the numbers of the stations changed in 2021)
    g = d[d.s.ne("")].groupby(["y", "City"]).s.nunique().reset_index(name="n")
    out.append(pd.DataFrame({"Part": "Stations in a year", "Year_no": g.y, "City": g.City, "Stations_n": g.n}))
    t = pd.concat(out, ignore_index=True)
    # ends in New York
    ny = w[w.ei.ne("") & ~w.ei.str.match("^(JC|HB)")]
    print("ended in New York", len(ny), ny.e.value_counts().head(5).to_dict(), "no end station", w.ei.eq("").sum())
    for c in ("Year_no", "Hour_no", "Trips_n", "Stations_n", "There_n", "Back_n", "Electric_n", "Member_n", "Ends_n", "Am_out", "Am_in", "Pm_out", "Pm_in"):
        t[c] = t[c].astype("Int64")
    for c in ("City", "Rider", "Bike", "Trip_length", "Weekday", "Month_name", "Period", "Station", "Way", "Link", "Link_band", "Cell", "Opened"):
        t[c] = t[c].fillna("(all)")
    t["Hour_text"] = t.Hour_no.map(lambda v: f"{int(v):02d}h" if pd.notna(v) else "(all)")
    t["Date"] = t.Date.fillna("")
    t.to_csv(CLEAN / "jcbikes.csv", index=False)
    print(len(t), t.Part.value_counts().to_dict())
    pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 200)
    print(t[t.Part.str.startswith("Typical")].dropna(axis=1, how="all").to_string())
    print(t[t.Part == "Stations in a year"][["Year_no", "City", "Stations_n"]].to_string())
    s = st.assign(net=st.Am_in - st.Am_out, pnet=st.Pm_in - st.Pm_out).sort_values("net")
    print(s[["Station", "City", "Trips_n", "Am_out", "Am_in", "Pm_out", "Pm_in", "net", "pnet"]].iloc[list(range(14)) + list(range(-14, 0))].to_string())
    print(st.groupby("Opened").agg(n=("Station", "size"), t=("Trips_n", "sum")))
    print(b.head(20).assign(a=b.si.map(name), z=b.ei.map(name)).to_string())
    q = b[b["all"] >= 5000].assign(r=lambda q: q.there / q.back, a=b.si.map(name), z=b.ei.map(name)).sort_values("r", ascending=False)
    print(q.head(15).to_string())
    s = st[st.Trips_n > 10000].assign(es=st.Electric_n / st.Trips_n).sort_values("es")
    print(s[["Station", "Trips_n", "es"]].iloc[list(range(10)) + list(range(-14, 0))].to_string())


if __name__ == "__main__":
    main()
