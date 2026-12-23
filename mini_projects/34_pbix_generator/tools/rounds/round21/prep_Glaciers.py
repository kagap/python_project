"""Round 21: the clean table of the glaciers. python -I prep_Glaciers.py RAW_DIR CLEAN_DIR"""
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "Glaciers", Path(sys.argv[2])
Z = zipfile.ZipFile(RAW / "fog.zip")
read = lambda n, **k: pd.read_csv(Z.open(f"data/{n}.csv"), low_memory=False, keep_default_na=False, na_values=[""], **k)
REG = {"01": "Alaska", "02": "Western Canada and US", "03": "Arctic Canada North", "04": "Arctic Canada South", "05": "Greenland edge", "06": "Iceland", "07": "Svalbard", "08": "Scandinavia", "09": "Russian Arctic", "10": "North Asia", "11": "Central Europe", "12": "Caucasus, Middle East", "13": "Central Asia",
       "14": "South Asia West", "15": "South Asia East", "16": "Tropics", "17": "Southern Andes", "18": "New Zealand", "19": "Antarctic islands", "20": "Antarctic mainland"}
# the 61 "reference glaciers" of wgms.ch/products_ref_glaciers, matched by hand to the numbers of the database: (number, name as shown here)
REF = {90: "Gulkana", 94: "Wolverine", 76: "Columbia (Cascades)", 1367: "Easton", 3334: "Lemon Creek", 79: "Rainbow", 205: "South Cascade", 45: "Helm", 57: "Peyto", 41: "Place", 39: "Devon Ice Cap NW", 16: "Meighen Ice Cap", 3690: "Melville South Ice Cap", 0: "White", 3067: "Brúarjökull", 3069: "Eyjabakkajökull",
       3088: "Hofsjökull E", 3089: "Hofsjökull N", 3090: "Hofsjökull SW", 3126: "Tungnárjökull", 292: "Austre Brøggerbreen", 291: "Midtre Lovénbreen", 317: "Ålfotbreen", 298: "Engabreen", 299: "Gråsubreen", 300: "Hellstugubreen", 323: "Langfjordjøkelen", 290: "Nigardsbreen", 2296: "Rembesdalskåka", 302: "Storbreen",
       1461: "Mårmaglaciären", 334: "Rabots glaciär", 342: "Riukojietna", 332: "Storglaciären", 1305: "Goldbergkees", 491: "Hintereisferner", 480: "Jamtalferner", 507: "Kesselwandferner", 566: "Pasterze", 489: "Vernagtferner", 394: "Allalin", 463: "Basòdino", 2660: "Clariden", 367: "Giétro", 359: "Gries", 408: "Silvretta",
       942: "Maladeta", 354: "Argentière", 356: "Saint Sorlin", 635: "Caresèr", 1264: "Ciardoney", 726: "Djankuat", 761: "Garabashi", 794: "Leviy Aktru", 732: "Abramov", 753: "Golubin", 813: "Kara-Batkak", 817: "Tuyuksuyskiy", 853: "Urumqi No. 1", 26615: "Zongo", 1344: "Echaurren Norte"}
LAND = {"US": "United States", "CA": "Canada", "IS": "Iceland", "SJ": "Svalbard", "NO": "Norway", "SE": "Sweden", "AT": "Austria", "CH": "Switzerland", "ES": "Spain", "FR": "France", "IT": "Italy", "RU": "Russia", "KG": "Kyrgyzstan", "KZ": "Kazakhstan", "CN": "China", "BO": "Bolivia", "CL": "Chile", "AR": "Argentina", "NZ": "New Zealand"}
assert len(REF) == 61
g = read("glacier").set_index("id")
g["Region"] = g.gtng_region.str[:2].map(REG)

# 1 satellites: Hugonnet et al. (2021), four periods of five years and the whole twenty
h = read("change", usecols=["glacier_id", "begin_date", "end_date", "area", "elevation_change", "volume_change", "references"])
h = h[h.references.fillna("").str.startswith("Hugonnet")]
h["Region"], h["lon"], h["lat"] = h.glacier_id.map(g.Region), h.glacier_id.map(g.longitude), h.glacier_id.map(g.latitude)
a, b = h.begin_date.str[:4].astype(int) + 1, h.end_date.str[:4].astype(int)
h["Period"] = a.astype(str) + " to " + b.astype(str)
whole = h[h.Period.eq("2000 to 2019")]
w = whole.assign(x=(whole.lon // 1.5) * 1.5 + 0.75, y=(whole.lat // 1) * 1 + 0.5, down=whole.volume_change.lt(0).astype(int))
cell = w.groupby(["x", "y"]).agg(Glaciers_n=("area", "size"), Area_km2=("area", "sum"), Volume_km3=("volume_change", "sum"), Region=("Region", lambda s: s.mode()[0])).reset_index()
rate = cell.Volume_km3 / cell.Area_km2 / 20
cell["Change_band"] = pd.cut(rate, [-99, -1.5, -1, -0.5, -0.25, 0, 99], labels=["1 Over 1.5 m thinner", "2 1 to 1.5 m", "3 0.5 to 1 m", "4 0.25 to 0.5 m", "5 Up to 0.25 m", "6 Thicker"]).astype(str)
cell["Part"], cell["Cell"] = "Cell", ["c" + str(i) for i in range(len(cell))]
cell = cell.rename(columns={"x": "Lon", "y": "Lat"})
sat = h.assign(Thinning_n=h.volume_change.lt(0).astype(int)).groupby(["Region", "Period"]).agg(Glaciers_n=("area", "size"), Area_km2=("area", "sum"), Volume_km3=("volume_change", "sum"), Thinning_n=("Thinning_n", "sum")).reset_index().assign(Part="Satellite")
for t in (cell, sat):
    t["Area_km2"], t["Volume_km3"] = (t.Area_km2 / 1e6).round(3), (t.Volume_km3 / 1e9).round(5)

# 2 stakes and pits: annual, winter and summer balance in metres of water
m = read("mass_balance")
m = m[m.annual_balance.notna()]
m["Region"] = m.glacier_id.map(g.Region)
TIDY = {3396: "McCarty", 156: "Columbia (Alaska)", 4321: "Petersen (Novaya Zemlya)", 1015: "O'Higgins", 360: "Grosser Aletsch", 1641: "Pío XI", 2660: "Clariden", 573: "Stubacher Sonnblickkees"}
used = {}


def nice(i, s):
    """A readable name that belongs to one glacier only."""
    k = TIDY.get(i) or REF.get(i) or s.title()
    return k if used.setdefault(k, i) == i else f"{k} ({i})"


for i in [*REF, *TIDY]:
    nice(i, "")
m["Glacier"] = [nice(i, s) for i, s in zip(m.glacier_id, m.glacier_name)]
both = m.winter_balance.notna() & m.summer_balance.notna()
bal = pd.DataFrame({"Part": m.glacier_id.isin(REF).map({True: "Reference", False: "Other glaciers"}), "Glacier": m.Glacier, "Country": m.country.map(LAND).fillna(m.country), "Region": m.Region, "Year_no": m.year, "Balance": m.annual_balance, "Winter": m.winter_balance.where(both), "Summer": m.summer_balance.where(both)})
ref = bal[bal.Part.eq("Reference")]
rm = ref.groupby(["Region", "Year_no"]).Balance.mean().unstack("Region")
world = rm[rm.index >= 1970].mean(axis=1)
print("regions in the mean", rm[rm.index >= 1970].notna().sum(axis=1).to_dict())
line = [pd.DataFrame({"Part": "Running total", "Line": "Mean of the regions", "Year_no": world.index, "Total": world.cumsum().values})]
for r in rm:
    s = rm.loc[1990:, r]
    if s.notna().all() or s.isna().sum() <= 0:
        line.append(pd.DataFrame({"Part": "Running total by region", "Line": r, "Year_no": s.index, "Total": s.cumsum().values}))
    else:
        print("no full line since 1990:", r, s[s.isna()].index.tolist())
line = pd.concat(line)
yearly = pd.DataFrame({"Part": "World year", "Year_no": world.index, "Balance": world.values, "Sign_band": pd.cut(world, [-9, -1, -0.5, 0, 9], labels=["1 Loss over 1 m", "2 Loss of 0.5 to 1 m", "3 Loss under 0.5 m", "4 Gain"]).astype(str).values})

# 3 fronts
f = read("front_variation")
f = f[f.series_id.eq(0)]
f["b"], f["e"] = pd.to_datetime(f.begin_date, errors="coerce"), pd.to_datetime(f.end_date, errors="coerce")
f["Year_no"] = f.end_date.str[:4].astype(int)
f["span"] = f.Year_no - pd.to_numeric(f.begin_date.str[:4])
f["Move"] = f.length_change_direction.fillna(f.length_change.map(lambda v: None if v != v else "advance" if v > 0 else "retreat" if v < 0 else "stationary")).map({"advance": "Advance", "retreat": "Retreat", "stationary": "No change"})
f["Region"] = f.glacier_id.map(g.Region)
s = f[f.span.between(0, 3) & f.Move.notna() & f.Year_no.ge(1890)]
front = s.assign(Decade=(s.Year_no // 10 * 10).astype(str) + "s").groupby(["Region", "Decade", "Move"]).size().rename("Fronts_n").reset_index().assign(Part="Front")


def chain(t):
    """The measurements of one glacier that do not overlap and cover the most time: (metres, first year, last year)."""
    t = t[t.length_change.notna() & t.b.notna() & t.b.ge("1850-01-01")].sort_values("e")
    v = list(zip(t.b, t.e, t.length_change))
    best = []
    for i, (b0, e0, _) in enumerate(v):
        prev = max(((best[j][0], best[j][1], j) for j in range(i) if v[j][1] <= b0), default=(0, 0, -1))
        best.append((prev[0] + (e0 - b0).days, prev[1] + 1, prev[2]))
    if not best:
        return None
    i, ids = max(range(len(best)), key=lambda k: best[k][:2]), []
    while i >= 0:
        ids.append(i)
        i = best[i][2]
    return pd.DataFrame([v[i] for i in reversed(ids)], columns=["b", "e", "d"])


ok = pd.concat([c.assign(glacier_id=i) for i, t in f.groupby("glacier_id") if (c := chain(t)) is not None])
name = f.groupby("glacier_id").agg(n=("glacier_name", "first"), c=("country", "first"), r=("Region", "first"))
tot = ok.groupby("glacier_id").agg(Metres=("d", "sum"), a=("b", "min"), z=("e", "max"), days=("d", "size"), cover=("d", "size")).reset_index()
tot["cover"] = tot.glacier_id.map(ok.assign(k=(ok.e - ok.b).dt.days).groupby("glacier_id").k.sum()) / (tot.z - tot.a).dt.days.clip(lower=1)
tot["Glacier"], tot["Country"], tot["Region"] = [nice(i, name.n[i]) for i in tot.glacier_id], tot.glacier_id.map(name.c).map(lambda c: LAND.get(c, c)), tot.glacier_id.map(name.r)
print(tot.nsmallest(24, "Metres").to_string(), tot.nlargest(5, "Metres").to_string())
total = pd.DataFrame({"Part": "Front total", "Glacier": tot.Glacier, "Country": tot.Country, "Region": tot.Region, "First_year": tot.a.dt.year, "Year_no": tot.z.dt.year, "Metres": tot.Metres.round(0), "Covered": tot.cover.round(3)})
FAMOUS = {360: "Aletsch (CH)", 473: "Rhone (CH)", 1673: "Morteratsch (CH)", 566: "Pasterze (AT)", 290: "Nigardsbreen (NO)", 314: "Briksdalsbreen (NO)"}
path = ok[ok.glacier_id.isin(FAMOUS)].assign(Year_no=lambda t: t.e.dt.year)
path = path[path.b.ge("1900-01-01")]
path = path.assign(Metres=path.groupby("glacier_id").d.cumsum(), Line=path.glacier_id.map(FAMOUS))
print(path.groupby("Line").agg(n=("d", "size"), a=("Year_no", "min"), z=("Year_no", "max"), m=("Metres", "last")))
path = path.groupby(["Line", "Year_no"]).Metres.last().reset_index().assign(Part="Front path")

t = pd.concat([cell, sat, bal, line, yearly, front, total, path])
for c in ("Region", "Period", "Glacier", "Country", "Line", "Decade", "Move", "Change_band", "Sign_band", "Cell"):
    t[c] = t[c].fillna("(all)")
t["Year_text"] = t.Year_no.map(lambda v: f"’{int(v) % 100:02d}" if v == v else "(all)")
for c in ("Year_no", "Glaciers_n", "Thinning_n", "Fronts_n", "First_year"):
    t[c] = t[c].astype("Int64")
t = t.round({"Balance": 4, "Total": 4, "Metres": 1})
t.to_csv(CLEAN / "glaciers.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), cell.Change_band.value_counts().to_dict())
print(world.round(2).to_dict())
print(world.cumsum().iloc[-1], ref.groupby("Year_no").size().loc[1970:].to_dict())
