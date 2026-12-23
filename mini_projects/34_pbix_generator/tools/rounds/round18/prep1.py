"""Round 18, part 1: Polish surnames, British cars, powerlifting. python prep1.py RAW OUT surnames|cars|lifting"""
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT, what = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]


def save(x, name):
    x.to_csv(OUT / name, index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d")
    print(name, x.shape, list(x.columns))


ANIMALS = "Zając Wilk Lis Sikora Kruk Gołąb Baran Kozioł Kogut Czapla Jeleń Niedźwiedź Słowik Szczygieł Wróbel Sowa Borsuk Kos Dudek Sroka Bocian Bąk Mucha Komar Chrząszcz Żuk Karp Szczupak Śledź Kania Czyż Gil Jastrząb Sokół Wrona Kaczor Kaczmarek Koza Kot Kociuba Mróz Pająk Mazur Żaba Bielik Krupa Zięba Drozd Kukułka Skowronek Jaskółka Kawka Szpak Gawron Orzeł Ryś Żubr Tur Bober Wydra Jeż Krawczyk Ryba Okoń Lin".split()
NOT_ANIMAL = {"Kaczmarek", "Mazur", "Krawczyk", "Mróz", "Krupa", "Kociuba"}
TRADES = "Kowal Kowalczyk Krawiec Krawczyk Szewc Szewczyk Młynarz Młynarczyk Piekarz Piekarczyk Bednarz Bednarczyk Bednarek Kołodziej Kołodziejczyk Kucharz Kucharczyk Rybak Rybarczyk Garncarz Garncarczyk Cieśla Cieślak Cieślik Stolarz Stolarczyk Tokarz Tokarczyk Kaczmarek Kaczmarczyk Karczmarz Karczmarczyk Owczarz Owczarek Owczarczyk Pisarz Pisarczyk Kuśnierz Ślusarz Ślusarczyk Tkacz Tkaczyk Woźniak Woźny Sołtys Sołtysiak Sołtysik Wójcik Wójtowicz Wójt Organista Organiściak Skrzypek Skrzypczak Skrzypczyk Bartnik Leśniak Leśnik Murarz Murarczyk Zdun Zduńczyk Rzeźnik Masarz Masarczyk Pasterz Koniarz Włodarz Włodarczyk Włodarek Gajda Dudziak Hajduk Szklarz Szklarczyk Złotnik Kramarz Kramarczyk Kapusta".split()
FOOD = "Kapusta Groch Pietruszka Cebula Marchewka Ogórek Burak Rzepka Rzepa Malina Jagoda Wiśnia Śliwa Śliwka Gruszka Jabłoński Kasza Sałata Czosnek Chrzan Miód Masło Ser Serek Kiełbasa Chleb Bułka Pieróg Kluska Grzyb Bób Fasola Słonina Piwko Orzech Dynia Papryka Koper Makuch Pączek Barszcz Żur Żurek".split()


def ending(n):
    for e, lab in (("ski", "-ski, -cki, -dzki"), ("cki", "-ski, -cki, -dzki"), ("dzki", "-ski, -cki, -dzki"), ("icz", "-icz, -owicz"), ("czyk", "-czyk"), ("czak", "-ak"), ("iak", "-ak"), ("ak", "-ak"), ("ik", "-ik, -yk"), ("yk", "-ik, -yk"), ("ek", "-ek"), ("uk", "-uk"), ("ko", "-ko")):
        if n.endswith(e):
            return lab
    return "another ending"


def surnames():
    rd = lambda f: pd.read_excel(RAW / f"surnames/{f}.xlsx", header=0, keep_default_na=False)
    nat = []
    for f, sex in (("1148808_m", "Men"), ("1148811_f", "Women")):
        d = rd(f)
        d.columns = ["n", "People"]
        nat.append(d.assign(Sex=sex))
    voi = []
    for f, sex in (("1148786_m_voiv", "Men"), ("1148790_f_voiv", "Women")):
        d = rd(f)
        d.columns = ["Region", "n", "People"]
        voi.append(d.assign(Sex=sex))
    nat, voi = pd.concat(nat), pd.concat(voi)
    for d in (nat, voi):
        d["n"] = d.n.astype(str).str.strip().str.upper()
        d["People"] = pd.to_numeric(d.People, errors="coerce").fillna(0).astype(int)
    men = set(nat[nat.Sex == "Men"].n)

    def family(n):                                   # KOWALSKA goes with KOWALSKI when the male form exists; double names likewise, part by part
        p = [x[:-1] + "I" if x.endswith(("SKA", "CKA", "DZKA")) else x for x in n.split("-")]
        m = "-".join(p)
        return m if m != n and m in men else n

    f = {n: family(n) for n in set(nat.n) | set(voi.n)}
    nat["f"], voi["f"] = nat.n.map(f), voi.n.map(f)
    tot = nat.groupby("f").People.sum()
    forms = tot.index.size
    print("people", tot.sum(), "families", forms, "forms", nat.n.nunique(), "by region", voi.People.sum(), "regions", voi.Region.nunique())
    print("rarest", tot.min(), (tot <= 5).sum(), (tot < 100).sum())
    band = pd.cut(tot, [0, 9, 99, 999, 9999, 49999, 1e9], labels=["1 Under 10 people", "2 10 to 99", "3 100 to 999", "4 1,000 to 9,999", "5 10,000 to 49,999", "6 50,000 and over"]).astype(str)
    named = set(tot[tot >= 1500].index)
    nice = lambda n: "-".join(w.capitalize() for w in n.split("-"))
    g = voi.groupby(["f", "Region", "Sex"]).People.sum().reset_index()
    share = g.groupby(["f", "Region"]).People.sum().reset_index()
    home = share.sort_values("People").drop_duplicates("f", keep="last").set_index("f")
    rest = nat.groupby(["f", "Sex"]).People.sum().sub(voi.groupby(["f", "Sex"]).People.sum(), fill_value=0).clip(lower=0).reset_index()
    rest["Region"] = "(NO PERMANENT ADDRESS)"
    x = pd.concat([g, rest])
    x["Surname"] = [nice(n) if n in named else "All rarer surnames" for n in x.f]
    end = {n: ending(n.lower().split("-")[-1]) for n in tot.index}
    x["Ending"], x["Rarity"] = x.f.map(end), x.f.map(band)
    x["Double"] = np.where(x.f.str.contains("-"), "Double surname", "Single surname")
    an, tr, fo = {a for a in ANIMALS} - NOT_ANIMAL, set(TRADES), set(FOOD)
    x["Meaning"] = [("Animals" if s in an else "Trades and offices" if s in tr else "Food and plants" if s in fo else "Not sorted") for s in x.Surname]
    REG = {"DOLNOŚLĄSKIE": "Lower Silesia", "KUJAWSKO-POMORSKIE": "Kuyavia-Pomerania", "LUBELSKIE": "Lublin", "LUBUSKIE": "Lubusz", "ŁÓDZKIE": "Łódź", "MAŁOPOLSKIE": "Lesser Poland", "MAZOWIECKIE": "Masovia", "OPOLSKIE": "Opole", "PODKARPACKIE": "Subcarpathia", "PODLASKIE": "Podlasie", "POMORSKIE": "Pomerania", "ŚLĄSKIE": "Silesia", "ŚWIĘTOKRZYSKIE": "Świętokrzyskie", "WARMIŃSKO-MAZURSKIE": "Warmia-Masuria", "WIELKOPOLSKIE": "Greater Poland", "ZACHODNIOPOMORSKIE": "West Pomerania"}
    print("other regions", sorted(set(x.Region) - set(REG)))
    hm = {n: REG.get(r, "Other") for n, r in home.Region.items()}
    covered = voi.groupby("f").People.sum().reindex(tot.index).fillna(0) / tot                 # the regional file holds only people with a permanent address
    hm = {n: h if covered.get(n, 0) >= 0.5 else "(few with a permanent address)" for n, h in hm.items()}
    x["Home_region"] = [hm.get(n, "Other") if n in named else "(rarer surnames)" for n in x.f]
    x["Region"] = x.Region.map(REG).fillna("Region not given")
    first = x.assign(i=range(len(x))).groupby("f").i.min()
    x["Surnames_count"] = 0
    x.iloc[first.values, x.columns.get_loc("Surnames_count")] = 1
    k = ["Surname", "Region", "Sex", "Ending", "Rarity", "Double", "Meaning", "Home_region"]
    x = x.groupby(k)[["People", "Surnames_count"]].sum().reset_index()
    save(x[(x.People > 0) | (x.Surnames_count > 0)], "surnames.csv")


def cars():
    d = pd.read_csv(RAW / "cars/veh0120.csv", low_memory=False)
    d = d[d.BodyType == "Cars"]
    q = [c for c in d.columns if c[:4].isdigit()]
    keep = [c for c in q if c.endswith("Q4")] + [max(q)]
    print("quarters", min(q), max(q), keep[-3:], len(keep))
    for c in keep:
        d[c] = pd.to_numeric(d[c], errors="coerce").fillna(0)
    d["Fuel"] = d.Fuel.map(lambda f: "Electric" if f in ("Battery electric", "Fuel cell electric", "Range extended electric") else "Hybrid" if "ybrid" in f else f if f in ("Petrol", "Diesel") else "Gas and other")
    g = d.groupby(["Make", "GenModel", "Fuel", "LicenceStatus"])[keep].sum()
    x = g.stack().rename("Cars_count").reset_index()
    x["Year"] = x.level_4.str[:4].astype(int)
    x["Moment"] = np.where(x.level_4 == max(q), "Newest", "End of the year")
    t = x[x.LicenceStatus == "Licensed"].groupby(["Make", "GenModel", "Year"]).Cars_count.sum().unstack(fill_value=0)
    peak, py, now = t.max(axis=1), t.idxmax(axis=1), t[max(t.columns)]
    small = (peak < 2000) | t.index.get_level_values("GenModel").str.contains("MODEL MISSING")
    left = now / peak.where(peak > 0)
    fate = pd.cut(left, [-1, 0.01, 0.05, 0.25, 0.75, 2], labels=["1 Under 1% left", "2 1 to 5% left", "3 5 to 25% left", "4 25 to 75% left", "5 Over 75% left"]).astype(str)
    i = pd.MultiIndex.from_frame(x[["Make", "GenModel"]])
    x["Peak_cars"], x["Peak_year"], x["Fate"], x["small"] = peak.reindex(i).values, py.reindex(i).values, fate.reindex(i).values, small.reindex(i).fillna(True).astype(bool).values
    x["Model"] = np.where(x.small, "Rarer models", x.GenModel.str.title().str.replace(r"\b(Bmw|Mg|Vw|Gt|Gti|Tt|Mx|Rav4|Crv|Ds|Xc|Ii|Iii)\b", lambda m: m.group(0).upper(), regex=True))
    x["Fate"] = np.where(x.small | x.Fate.eq("nan"), "6 Rarer models", x.Fate)
    x.loc[x.small, ["Peak_cars", "Peak_year"]] = [0, 0]
    x["Make"] = np.where(x.groupby("Make").Cars_count.transform("max") < 3000, "Other makes", x.Make.str.title().replace({"Bmw": "BMW", "Mg": "MG", "Byd": "BYD", "Ds": "DS", "Gwm": "GWM"}))
    x["Status"] = x.LicenceStatus.map({"Licensed": "On the road", "SORN": "Off the road (SORN)"})
    x = x.groupby(["Year", "Moment", "Make", "Model", "Fuel", "Status", "Fate", "Peak_year", "Peak_cars"]).Cars_count.sum().reset_index()
    x = x[x.Cars_count > 0]
    x[["Cars_count", "Peak_cars"]] = x[["Cars_count", "Peak_cars"]].astype(int)
    save(x, "cars.csv")


def lifting():
    z = zipfile.ZipFile(RAW / "lifting/opl.zip")
    n = [i for i in z.namelist() if i.endswith(".csv")][0]
    use = ["Name", "Sex", "Event", "Equipment", "Age", "BodyweightKg", "Best3SquatKg", "Best3BenchKg", "Best3DeadliftKg", "TotalKg", "Place", "Dots", "Tested", "Country", "Date", "MeetCountry", "Sanctioned"]
    d = pd.read_csv(z.open(n), usecols=use, low_memory=False, dtype={"Place": str})
    print("entries", len(d), "people", d.Name.nunique(), d.Date.min(), d.Date.max(), d.Event.value_counts().to_dict(), d.Sex.value_counts().to_dict())
    d = d[d.Sanctioned.ne("No")]
    d["Year"] = d.Date.str[:4].astype(int)
    d = d[d.Year >= 1975]
    eq = {"Raw": "Raw", "Wraps": "Knee wraps", "Single-ply": "Suit (single-ply)", "Multi-ply": "Suit (multi-ply)", "Unlimited": "Suit (multi-ply)", "Straps": "Raw"}
    full = d.Event.eq("SBD") & d.TotalKg.gt(0)
    top = d.MeetCountry.value_counts().index[:35]
    lab = lambda s, b, l: pd.cut(s, b, labels=l).astype(object).fillna("Not known")
    x = pd.DataFrame({"Year": d.Year, "Sex": d.Sex.map({"M": "Men", "F": "Women"}).fillna("Mx"), "Equipment": d.Equipment.map(eq), "Event": d.Event.map({"SBD": "Full (three lifts)", "B": "Bench press only", "D": "Deadlift only"}).fillna("Other"),
                      "Age_band": lab(d.Age, [0, 17.9, 22.9, 29.9, 39.9, 49.9, 59.9, 69.9, 120], ["1 Under 18", "2 18 to 22", "3 23 to 29", "4 30 to 39", "5 40 to 49", "6 50 to 59", "7 60 to 69", "8 70 and over"]),
                      "Weight_band": lab(d.BodyweightKg, [0, 60, 70, 80, 90, 100, 110, 125, 400], ["1 Up to 60 kg", "2 60 to 70 kg", "3 70 to 80 kg", "4 80 to 90 kg", "5 90 to 100 kg", "6 100 to 110 kg", "7 110 to 125 kg", "8 Over 125 kg"]),
                      "Meet_country": d.MeetCountry.where(d.MeetCountry.isin(top), "Other countries"), "Lifter": "(not named)", "Entries_count": 1, "Debut_count": 0, "Full_count": full.astype(int), "Failed_count": (d.Place == "DQ").astype(int), "Squat_sum": d.Best3SquatKg.clip(lower=0).where(full, 0), "Bench_sum": d.Best3BenchKg.clip(lower=0).where(full, 0),
                      "Deadlift_sum": d.Best3DeadliftKg.clip(lower=0).where(full, 0), "Total_sum": d.TotalKg.where(full, 0), "Weight_sum": d.BodyweightKg.where(full, 0).fillna(0), "Best_total": 0.0, "Best_dots": 0.0})
    x.loc[d.sort_values("Date").drop_duplicates("Name").index, "Debut_count"] = 1
    raw = d[full & d.Equipment.eq("Raw")]
    bests = {by: raw.sort_values(by, ascending=False).drop_duplicates("Name") for by in ("TotalKg", "Dots")}
    stars = {s: set().union(*(b[b.Sex == s].Name[:40] for b in bests.values())) for s in ("M", "F")}
    for col, by in (("Best_total", "TotalKg"), ("Best_dots", "Dots")):
        b = bests[by]
        for s in ("M", "F"):
            i = b[(b.Sex == s) & b.Name.isin(stars[s])].index
            x.loc[i, col] = raw.loc[i, by]
            x.loc[i, "Lifter"] = raw.loc[i, "Name"].str.replace(r" #\d+$", "", regex=True)
    k = ["Year", "Sex", "Equipment", "Event", "Age_band", "Weight_band", "Meet_country", "Lifter"]
    c = [y for y in x.columns if y.endswith(("_count", "_sum"))]
    x = x.groupby(k, dropna=False).agg({**{y: "sum" for y in c}, "Best_total": "max", "Best_dots": "max"}).reset_index()
    x[["Squat_sum", "Bench_sum", "Deadlift_sum", "Total_sum", "Weight_sum"]] = x[["Squat_sum", "Bench_sum", "Deadlift_sum", "Total_sum", "Weight_sum"]].round().astype(int)
    save(x, "lifting.csv")


globals()[what]()
