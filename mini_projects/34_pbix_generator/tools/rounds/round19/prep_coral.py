"""Round 19: the stations of Coral Reef Watch by month. python -I prep_coral.py RAW OUT"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LEVEL = ["0 No stress", "1 Watch", "2 Warning", "3 Alert level 1", "4 Alert level 2", "5 Alert level 3", "6 Alert level 4", "7 Alert level 5"]

FIX = {"Costa Rica Pacific": "East Pacific", "Christmas Island, Australia": "Indian Ocean", "Pulu Keeling, Australia": "Indian Ocean"}


def area(lon, lat):
    """My own grouping of the stations by position."""
    if lon < -100 or (lon < -77 and lat < 8.7) or (lon < -85.3 and lat < 14.5):
        return "East Pacific" if lon > -120 else "Pacific islands"
    if lon < 25:
        return "Caribbean and Atlantic" if lon > -100 else "Pacific islands"
    if lon < 60 and lat > 10.5 and not (lon > 50 and lat < 13.5):
        return "Red Sea and Gulf"
    if 110 < lon < 156 and lat < -10:
        return "Australia"
    if lon < 94:
        return "Indian Ocean"
    if lon < 131.5 or (lon < 141 and lat < 3):
        return "East and Southeast Asia" if lat > -11 else "Australia"
    return "Pacific islands"


def one(f):
    L = f.read_text(encoding="latin1").splitlines()
    i = next(k for k, x in enumerate(L) if x.startswith("YYYY"))
    d = pd.DataFrame([x.split() for x in L[i + 1:] if x.strip()], columns=["y", "m", "d", "smin", "smax", "sst", "ssta", "hs", "dhw", "baa"]).astype(float)
    ok = (d.sst > -5) & (d.dhw >= 0) & (d.baa >= 0)
    bad, d = (~ok).sum(), d[ok & (d.y >= 1986)]
    g = d.groupby(["y", "m"]).agg(Sst=("sst", "mean"), Warmer=("ssta", "mean"), Dhw=("dhw", "max"), Lv=("baa", "max"), Days_count=("sst", "size"), Alert_days=("baa", lambda s: (s >= 3).sum())).reset_index()
    lon, lat = float(L[4]), float(L[7])
    g["Station"], g["Lon"], g["Lat"], g["Area"], g["Bad"] = L[1].strip(), lon, lat, FIX.get(L[1].strip(), area(lon, lat)), bad
    return g


def main():
    with ProcessPoolExecutor(6) as e:
        x = pd.concat(e.map(one, sorted((RAW / "coral").glob("*.txt"))), ignore_index=True)
    print("bad days", x.groupby("Station").Bad.first().sum(), "stations", x.Station.nunique(), "months", x.groupby("Station").size().describe().to_dict())
    x["Date"] = pd.to_datetime(dict(year=x.y, month=x.m, day=1))
    x["Month_name"] = x.m.map(lambda m: f"{int(m):02d} {MON[int(m) - 1]}")
    x["Month_level"] = x.Lv.astype(int).map(lambda v: LEVEL[v])
    lv = x.groupby(["Station", "y"]).Lv.transform("max").astype(int)
    pk = x.groupby(["Station", "y"]).Dhw.transform("max")
    first = ~x.duplicated(["Station", "y"])
    x["Year_level"] = lv.map(lambda v: LEVEL[v])
    x["Year_peak"] = pk.where(first).round(2)                                    # one row for each station and year holds its peak
    x["Year_row"], x["Year_alert"], x["Year_high"] = first.astype(int), (first & (lv >= 3)).astype(int), (first & (lv >= 4)).astype(int)
    rec = x.groupby("Station").Dhw.transform("max")
    x["Record_level"] = x.groupby("Station").Lv.transform("max").astype(int).map(lambda v: LEVEL[v])
    ry = x.loc[x.groupby("Station").Dhw.idxmax()].set_index("Station").y.astype(int)
    x["Record_year"] = x.Station.map(ry)
    x["Record_row"] = (~x.duplicated("Station")).astype(int)
    x["Period"] = x.y.map(lambda y: f"{int((y - 1) // 5 * 5 + 1)} to {min(int((y - 1) // 5 * 5 + 5), 2026)}")
    x["Period"] = x.Period.replace("2026 to 2026", "2026 only")
    x["Year_text"] = x.y.astype(int).astype(str)
    st = x.drop_duplicates("Station")
    for a, q in st.groupby("Area"):
        print(a, len(q), q.Station.tolist())
    print(st.Record_level.value_counts().to_dict(), st.Record_year.value_counts().head(12).to_dict())
    y = x[x.Year_row == 1].groupby("y").agg(p=("Year_peak", "mean"), a=("Year_alert", "sum"), h=("Year_high", "sum"))
    print(y.round(2).to_string())
    print(x.groupby("y").Warmer.mean().round(2).to_dict())
    print(x.loc[x.groupby("Station").Dhw.idxmax()].nlargest(10, "Dhw")[["Station", "y", "Dhw"]].values.tolist())
    x[["Sst", "Warmer", "Dhw"]] = x[["Sst", "Warmer", "Dhw"]].round(2)
    x = x[["Date", "Station", "Area", "Lon", "Lat", "Month_name", "Year_text", "Period", "Month_level", "Year_level", "Record_level", "Record_year", "Record_row", "Sst", "Warmer", "Dhw", "Alert_days", "Days_count", "Year_row", "Year_peak", "Year_alert", "Year_high"]]
    x.to_csv(OUT / "coral.csv", index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d")
    print(x.shape)


if __name__ == "__main__":
    main()
