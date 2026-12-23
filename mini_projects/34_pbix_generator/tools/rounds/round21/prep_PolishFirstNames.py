"""Round 21: first names of children in Poland -> firstnames.csv. python -I prep_PolishFirstNames.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "PolishFirstNames", Path(sys.argv[2])
SEX = {"K": "Girls", "M": "Boys"}
# the middle of each voivodeship (longitude, latitude), put in by hand, approximate
PLACE = {"Dolnośląskie": (16.4, 51.1), "Kujawsko-pomorskie": (18.5, 53.05), "Lubelskie": (22.9, 51.2), "Lubuskie": (15.3, 52.2), "Łódzkie": (19.4, 51.6), "Małopolskie": (20.3, 49.85), "Mazowieckie": (21.1, 52.35), "Opolskie": (17.9, 50.65),
         "Podkarpackie": (22.2, 49.95), "Podlaskie": (22.9, 53.3), "Pomorskie": (18.0, 54.2), "Śląskie": (19.0, 50.3), "Świętokrzyskie": (20.8, 50.75), "Warmińsko-mazurskie": (20.8, 53.85), "Wielkopolskie": (17.3, 52.3), "Zachodniopomorskie": (15.5, 53.6)}


def read(f):
    x = pd.read_csv(f, keep_default_na=False, dtype=str) if f.suffix == ".csv" else pd.read_excel(f, sheet_name=0, keep_default_na=False, dtype=str)
    if f.name == "pl_2000_2019.csv":
        x = x.set_axis(["Year_no", "First_name", "Children_n", "Sex"], axis=1)
    else:
        x = x.iloc[:, -3:].set_axis(["First_name", "Sex", "Children_n"], axis=1).assign(Year_no=f.name.split("_")[1], Region=x.iloc[:, 1] if f.name[0] == "w" else "")
    x["First_name"] = x.First_name.str.strip().str.title()
    x["Sex"] = x.Sex.str.strip().str[0].map(SEX)
    return x.astype({"Year_no": int, "Children_n": int})


p = pd.concat(read(f) for f in sorted(RAW.glob("pl_*")))
print("joined, spelled with a Turkish letter in the source:", p.duplicated(["Year_no", "Sex", "First_name"]).sum())
p = p.groupby(["Year_no", "Sex", "First_name"], as_index=False).Children_n.sum()
assert not p.duplicated(["Year_no", "Sex", "First_name"]).any()
tot = p.groupby(["Sex", "Year_no"]).Children_n.transform("sum")
p["Per_1000"] = p.Children_n / tot * 1000
p["Rank_no"] = p.groupby(["Sex", "Year_no"]).Children_n.rank(method="min", ascending=False).astype(int)
p["Order_no"] = p.sort_values(["Children_n", "First_name"], ascending=[False, True]).groupby(["Sex", "Year_no"]).cumcount() + 1
top = p.loc[p.sort_values(["Per_1000", "Year_no"], ascending=[False, True]).groupby(["Sex", "First_name"]).head(1).index].set_index(["Sex", "First_name"])
key = pd.MultiIndex.from_frame(p[["Sex", "First_name"]])
p["Best_year_and_name"] = [f"{top.at[k, 'Year_no']} {k[1]}" for k in key]
p["Best_rank"] = p.groupby(["Sex", "First_name"]).Rank_no.transform("min")
p["Letter"] = p.First_name.str[0]
share = (p.groupby(["Sex", "Year_no", "Letter"]).Children_n.sum() / p.groupby(["Sex", "Year_no"]).Children_n.sum()).groupby(["Sex", "Letter"]).max()          # the letters that were big in some year
main = {s: set(share[s].nlargest(12).index) for s in SEX.values()}
p["First_letter"] = [l if l in main[s] else "other" for l, s in zip(p.Letter, p.Sex)]
p["Letters_n"] = p.First_name.str.len() * p.Children_n                # for the average length, weighted by children
p["Ending"] = p.First_name.str[-1].eq("a").map({True: "Ends in a", False: "Other ending"})
p["Place_in_list"] = (p.Order_no <= 10).map({True: "Top ten", False: "Other names"})
p["Part"] = "Poland"

era = lambda a, b: p[p.Year_no.between(a, b)].groupby(["Sex", "First_name"]).Children_n.sum().div(p[p.Year_no.between(a, b)].groupby("Sex").Children_n.sum(), level="Sex") * 1000
c = pd.DataFrame({"Early": era(2000, 2002), "Late": era(2023, 2025)}).fillna(0).reset_index()
c = c[(c.Early >= 2) | (c.Late >= 2)].assign(Part="Change", Children_n=0)
c["Change"] = c.Late - c.Early
c = c.sort_values("Change", key=abs, ascending=False).reset_index(drop=True)
big = (c.groupby("Sex").cumcount() < 11) | c.Late.ge(32)                                               # the names that are written next to their dot; the others get blanks of different length
c["Dot_name"] = c.First_name.where(big, [" " + "\u00a0" * (i % 40 + 1) + "\u2009" * (i // 40) for i in c.index])

w = pd.concat(read(f) for f in sorted(RAW.glob("w_*")))
w["Region"] = w.Region.str.capitalize()
print("without a region", w[~w.Region.isin(PLACE)].groupby(["Year_no", "Region"]).Children_n.sum())
w = w[w.Region.isin(PLACE) & w.Year_no.between(2023, 2025)].groupby(["Region", "Sex", "First_name"], as_index=False).Children_n.sum()
w["Per_1000"] = w.Children_n / w.groupby(["Region", "Sex"]).Children_n.transform("sum") * 1000
nat = w.groupby(["Sex", "First_name"]).Children_n.sum().div(w.groupby("Sex").Children_n.sum(), level="Sex") * 1000
w["Times_n"] = w.Per_1000 / pd.MultiIndex.from_frame(w[["Sex", "First_name"]]).map(nat)
w["Regional_rank"] = w.groupby(["Region", "Sex"]).Children_n.rank(method="min", ascending=False)
fav = w[w.Regional_rank == 1].groupby(["Region", "Sex"]).First_name.agg(" and ".join).unstack()
w["Part"] = "Region"
w["Lon"], w["Lat"] = w.Region.map(lambda r: PLACE[r][0]), w.Region.map(lambda r: PLACE[r][1])
w["Favourite_boy"], w["Favourite_girl"] = w.Region.map(fav.Boys), w.Region.map(fav.Girls)
w["Local"] = ((w.Children_n >= 60) & (w.Times_n >= 2.15)).map({True: "Local", False: "Common"})

t = pd.concat([p, c, w], ignore_index=True)
for k in ("Region", "Best_year_and_name", "Letter", "First_letter", "Ending", "Place_in_list", "Favourite_boy", "Favourite_girl", "Local", "Dot_name"):
    t[k] = t[k].fillna("(all)")
for k in ("Year_no", "Rank_no", "Order_no", "Best_rank", "Letters_n", "Children_n"):
    t[k] = t[k].astype("Int64")
t["Period"] = t.Year_no.astype("string").fillna(t.Part.map({"Region": "2023 to 2025", "Change": "Two periods compared"}))
t.loc[t.Part.eq("Poland"), "Region"] = "Poland"
t["Per_1000"] = t.Per_1000.round(2)
front = ["Period", "Region", "Sex", "First_name", "Children_n", "Per_1000", "Rank_no", "Letter", "Part"]
t = t.drop(columns=["Regional_rank"]).round(4)[front + [c for c in t.columns if c not in front + ["Regional_rank"]]]
t.to_csv(CLEAN / "firstnames.csv", index=False)
print(len(t), t.Part.value_counts().to_dict(), {s: sorted(m) for s, m in main.items()})
for s in SEX.values():
    q = p[(p.Sex == s) & (p.Best_rank <= 3)].drop_duplicates("First_name")
    print(s, len(q), sorted(q.Best_year_and_name))
print(fav.to_string()); print(w[w.Local == "Local"].sort_values("Times_n", ascending=False)[["First_name", "Region", "Children_n", "Times_n"]].to_string())
print(p[p.Year_no.isin([2000, 2014, 2025]) & (p.Order_no <= 10)].groupby(["Sex", "Year_no"]).Per_1000.sum())
print(p[p.Order_no.eq(1)].pivot(index="Year_no", columns="Sex", values="First_name").to_string())
