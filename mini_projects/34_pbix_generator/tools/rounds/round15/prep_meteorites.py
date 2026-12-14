"""NASA Meteorite Landings (the Meteoritical Society database): one row a meteorite, with a type group, a mass class, a rule-based area and a 2-degree cell for the map."""
import re
import numpy as np
import pandas as pd

S = "C:/Users/Kamil/AppData/Local/Temp/claude/8623ec700f36ec7e/1fbf58bd-8fad-498e-8fe0-7c8f5d1741d0/scratchpad/data/pbi15"
m = pd.read_csv(f"{S}/raw/meteorites.csv")
print(m.shape, m.nametype.value_counts().to_dict(), m.fall.value_counts().to_dict())
m = m[m.nametype == "Valid"].copy()                  # Relict (heavily weathered, no longer classifiable) is left out
m = m.rename(columns={"mass (g)": "Mass_g", "recclass": "Class", "fall": "Fall", "name": "Name", "reclat": "Lat", "reclong": "Lon"})
m["Fall"] = m.Fall.map({"Fell": "Seen to fall", "Found": "Found on the ground"})
m["Year"] = pd.to_numeric(m.year, errors="coerce")
print("years", m.Year.min(), m.Year.max(), "missing", m.Year.isna().sum(), "above 2014", (m.Year > 2014).sum())
m = m[(m.Year.isna()) | ((m.Year >= 1000) & (m.Year <= 2014))]
m["Date"] = np.where(m.Year.notna(), m.Year.astype("Int64").astype(str) + "-01-01", None)
has_xy = m.Lat.notna() & m.Lon.notna() & ~((m.Lat == 0) & (m.Lon == 0)) & m.Lat.between(-90, 90) & m.Lon.between(-180, 180)
print("without coordinates", (~has_xy).sum())
m.loc[~has_xy, ["Lat", "Lon"]] = np.nan


def tgroup(c):
    c = str(c)
    if c.startswith("Iron") or c.startswith("Relict iron"):
        return "Iron"
    if re.match(r"^(Pallasite|Mesosiderite)", c):
        return "Stony-iron"
    if c.startswith("Martian") or c.startswith("Lunar"):
        return "From the Moon or Mars"
    if re.match(r"^(H|L|LL)(\d|/|~|-|\b)", c):
        return "Ordinary chondrite"
    if re.match(r"^C[A-Z]?\d?|^C-", c) and not c.startswith("Ch"):
        return "Carbonaceous chondrite"
    if re.match(r"^E[HL]?\d|^E\b|^EH|^EL", c):
        return "Enstatite chondrite"
    if re.match(r"^(R|K)\d", c):
        return "Other chondrite"
    if re.match(r"^(Eucrite|Diogenite|Howardite|Aubrite|Angrite|Ureilite|Acapulcoite|Lodranite|Brachinite|Winonaite|Achondrite|Chassignite|Nakhlite|Shergottite)", c):
        return "Achondrite (asteroids)"
    return "Other or ungrouped"


m["Type_group"] = m.Class.map(tgroup)
mass = m.Mass_g
m["Mass_class"] = np.select([mass.isna(), mass < 100, mass < 1000, mass < 10000, mass < 100000], ["0 Not stated", "1 Under 100 g", "2 100 g to 1 kg", "3 1 to 10 kg", "4 10 to 100 kg"], "5 100 kg and over")
lat, lon = m.Lat, m.Lon
rules = [
    (lat < -60, "Antarctica"),
    (lat.between(10, 33) & lon.between(40, 62), "Arabian Peninsula (Oman, Saudi Arabia, Yemen)"),
    (lat.between(15, 38) & lon.between(-20, 40), "Sahara and North Africa"),
    (lat.between(-45, -9) & lon.between(110, 155), "Australia"),
    (lat.between(35, 72) & lon.between(-12, 45), "Europe"),
    (lat.between(-35, 15) & lon.between(-20, 52), "Africa south of the Sahara"),
    (lat.between(8, 78) & lon.between(40, 180), "Asia"),
    (lat.between(15, 75) & lon.between(-170, -50), "North America"),
    (lat.between(-56, 15) & lon.between(-82, -34), "South America"),
]
m["Area"] = np.select([r[0].fillna(False) for r in rules], [r[1] for r in rules], default="Elsewhere")
m.loc[~has_xy, "Area"] = "No coordinates"
m["Cell"] = ((m.Lat // 2) * 2).astype("Int64").astype(str) + "," + ((m.Lon // 2) * 2).astype("Int64").astype(str)
m.loc[~has_xy, "Cell"] = None
m["Decade"] = np.where(m.Year.notna(), (m.Year // 10 * 10).astype("Int64").astype(str) + "s", "Year not stated")
m["Lat"] = m.Lat.round(3)
m["Lon"] = m.Lon.round(3)
m["Mass_g"] = m.Mass_g.round(1)
out = m[["Date", "Name", "Fall", "Type_group", "Class", "Mass_class", "Area", "Decade", "Mass_g", "Lat", "Lon", "Cell"]].sort_values(["Area", "Name"])
out.to_csv(f"{S}/clean/meteorites.csv", index=False)
print(out.shape, out.Date.notna().sum())
print(out.Fall.value_counts().to_dict())
print(out.Type_group.value_counts().to_dict())
print(out.Area.value_counts().to_dict())
print("total mass t", round(out.Mass_g.sum() / 1e6, 1), "heaviest", out.sort_values("Mass_g", ascending=False).head(5)[["Name", "Mass_g", "Fall", "Date"]].to_dict("records"))
y = out.assign(Year=out.Date.str[:4].astype("float"))
print("by decade (found):", y[y.Year >= 1960].groupby((y.Year // 10 * 10)).size().to_dict())
print("Antarctica share", round((out.Area == "Antarctica").mean() * 100, 1), "cells", out.Cell.nunique())
print("Class sample of Other:", out[out.Type_group == "Other or ungrouped"].Class.value_counts().head(12).to_dict())
