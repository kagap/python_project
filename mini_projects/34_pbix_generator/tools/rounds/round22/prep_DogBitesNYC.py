"""Round 22: the clean table of the dog bites in New York City. python -I prep_DogBitesNYC.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "DogBitesNYC", Path(sys.argv[2])
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")
SEASON = {**dict.fromkeys((12, 1, 2), "1 Winter"), **dict.fromkeys((3, 4, 5), "2 Spring"), **dict.fromkeys((6, 7, 8), "3 Summer"), **dict.fromkeys((9, 10, 11), "4 Autumn")}
# the first rule that fits a purebred text wins; the text of the report is free, so the spellings are joined here
RULES = [("Pit bull type", r"PIT ?-?BULL|STAFFORD|BULLY|\bPITT?\b"), ("German Shepherd", r"GERMAN SHE|G\.? ?SHEP"), ("Shih Tzu", r"SHIH|SHITZ"), ("Chihuahua", r"CHIHUA|CHIUA|CHIHAU"), ("Yorkshire Terrier", r"YORK"), ("Husky", r"HUSK"),
         ("Labrador", r"LABRADOR|\bLAB\b"), ("Golden Retriever", r"GOLDEN RET"), ("Rottweiler", r"ROTT"), ("Maltese", r"MALTESE"), ("French Bulldog", r"BULL ?DOG,? FRENCH|FRENCH BULL|FRENCHIE"), ("English Bulldog", r"BULL ?DOG,? ENGLISH|ENGLISH BULL ?DOG"),
         ("Bulldog, kind not given", r"^BULL ?DOG"), ("Poodle", r"POODLE"), ("Jack Russell", r"JACK RUS"), ("Cocker Spaniel", r"COCKER"), ("Shiba Inu", r"SHIBA"), ("Pomeranian", r"POMERAN"), ("Beagle", r"BEAGLE"), ("Boxer", r"BOXER"), ("Cane Corso", r"CANE CORSO"),
         ("Dachshund", r"DACHS|DASCH|DASHUND"), ("Australian Shepherd", r"AUSTRALIAN SHEP"), ("Doberman", r"DOBERM"), ("Corgi", r"CORGI"), ("Akita", r"AKITA"), ("Chow Chow", r"CHOW"), ("Schnauzer", r"SCHNAU"), ("Mastiff", r"MASTIFF"), ("Belgian Malinois", r"MALINOIS"), ("Bichon Frise", r"BICHON"), ("Havanese", r"HAVAN"), ("Pug", r"^PUG$"), ("Boston Terrier", r"BOSTON"), ("Shepherd, kind not given", r"^SHEP"), ("Terrier, kind not given", r"^TERRIER$")]
UNKNOWN = r"^$|^U[NK]+K?N?OWN?N?$|UNKNOWN|UNKOWN|UKNOWN|UNCERTAIN|UNSURE|NOT SURE|^N/?A$|^\?+$|^UNK"
CROSS = r"MIX|CROSS|\bX\b|/|MUTT|DOODLE|POO\b|PUGGLE|MORKIE|MALTIP"


def breed(s):
    """(breed, kind) of a reported text."""
    if s in ("AMERICAN PIT BULL TERRIER/PIT BULL", "AMERICAN PIT BULL MIX / PIT BULL MIX") or re.search(RULES[0][1], s):
        return "Pit bull type", "3 Pit bull type"           # pure and mixed together
    if re.search(UNKNOWN, s):
        return "Not known", "1 Breed not known"
    if re.search(CROSS, s):
        return "Other mixed dog", "2 Other mixed dog"
    for n, r in RULES[1:]:
        if re.search(r, s):
            return n, "4 Another named breed"
    return "Other breed", "4 Another named breed"


def years(s):
    """The age in years, only for texts that are certain."""
    s = s.strip().upper()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(Y|YRS?|YEARS?)?\.?", s)
    if m:
        return float(m[1]) if float(m[1]) <= 25 else None
    m = re.fullmatch(r"(\d+)\s*(M|MO|MOS|MTHS?|MONS?|MONTHS?)\.?", s)
    if m:
        return int(m[1]) / 12
    m = re.fullmatch(r"(\d+)\s*(W|WKS?|WEEKS?)", s)
    return int(m[1]) / 52 if m else None


def centre(g):
    """The centre of the biggest ring of a multipolygon."""
    best = (0, 0, 0)
    for p in g["coordinates"]:
        q, a, x, y = p[0], 0, 0, 0
        x0, y0 = q[0]
        for (x1, y1), (x2, y2) in zip(q, q[1:]):
            c = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            a, x, y = a + c, x + c * (x1 + x2 - 2 * x0), y + c * (y1 + y2 - 2 * y0)
        if a and abs(a) > abs(best[0]):
            best = (a, x0 + x / (3 * a), y0 + y / (3 * a))
    return best[1:]


d = pd.read_csv(RAW / "bites.csv", dtype=str, keep_default_na=False)
t = pd.to_datetime(d.dateofbite)
b = d.breed.str.strip().str.upper().map(breed)
age = d.age.map(years)
band = pd.cut(age, [-1, 0.999, 2.999, 5.999, 9.999, 99], labels=["1 Under 1 year", "2 1 to 2 years", "3 3 to 5 years", "4 6 to 9 years", "5 10 years or more"]).astype(object).fillna("6 Not known")
out = pd.DataFrame({"Part": "Bite", "Date": t.dt.strftime("%Y-%m-%d"), "Year_no": t.dt.year, "Month_name": t.dt.month.map(lambda m: MON[m - 1]), "Weekday": t.dt.dayofweek.map(DAYS.__getitem__), "Season": t.dt.month.map(SEASON),
                    "Borough": d.borough.replace("Other", "Outside the city"), "Breed": b.str[0], "Breed_kind": b.str[1], "Breed_reported": d.breed.str.strip().replace("", "(blank)"), "Age_years": age.round(2), "Age_band": band,
                    "Sex": d.gender.map({"M": "Male", "F": "Female", "U": "Not known"}), "Neutered": d.spayneuter.map({"true": "Reported as neutered", "false": "Not neutered or not known"})})
areas, zips = [], {}
for a in json.load(open(RAW / "areas.json", encoding="utf-8")):
    x, y = centre(a["the_geom"])
    if a["modzcta"] == "99999":
        continue
    areas.append((a["modzcta"], round(x, 4), round(y, 4), int(a["pop_est"])))
    for z in {q.strip() for q in (a["label"] + "," + a["zcta"]).split(",")}:
        zips.setdefault(z, a["modzcta"])
z = d.zipcode.map(zips)
z = z.where(d.borough.ne("Other"))
out["Zip_area"] = "ZIP " + z
out["Zip_known"] = z.notna().map({True: "Yes", False: "No"})
ar = pd.DataFrame(areas, columns=["z", "Lon", "Lat", "People"])
ar["Zip_area"] = "ZIP " + ar.z
main = out[out.Zip_area.notna()].groupby("Zip_area").Borough.agg(lambda s: s.value_counts().index[0])
cnt = out[out.Zip_area.notna()].groupby("Zip_area").size()
ar["Borough"], ar["Area_bites"] = ar.Zip_area.map(main), ar.Zip_area.map(cnt)
ar["Rate"] = (ar.Area_bites / ar.People * 10000 / 11).round(3)
ar["Rate_band"] = pd.cut(ar.Rate, [0, 1.5, 2.5, 3.5, 4.5, 99], labels=["1 Under 1.5", "2 1.5 to 2.5", "3 2.5 to 3.5", "4 3.5 to 4.5", "5 4.5 or more"]).astype(object)
ar.insert(0, "Part", "Area")
cal = pd.DataFrame({"t": pd.date_range("2015-01-01", "2025-12-31")})          # every day of the calendar, for bites a day
days = pd.DataFrame({"Part": "Day", "Year_no": cal.t.dt.year, "Month_name": cal.t.dt.month.map(lambda m: MON[m - 1]), "Weekday": cal.t.dt.dayofweek.map(DAYS.__getitem__), "Season": cal.t.dt.month.map(SEASON), "Day_n": 1})
days = days.groupby([c for c in days if c != "Day_n"], as_index=False).Day_n.sum()
out["Age_no"] = age.map(lambda v: int(v) if v == v and v < 21 else None)
out = pd.concat([out, ar.drop(columns="z"), days])
out["Zip_area"], out["Zip_known"], out["Rate_band"] = out.Zip_area.fillna("Not known"), out.Zip_known.fillna("Yes"), out.Rate_band.fillna("(bites)")
out["Borough"] = out.Borough.fillna("Not given")
for c in ("Month_name", "Weekday", "Season", "Breed", "Breed_kind", "Breed_reported", "Age_band", "Sex", "Neutered"):
    out[c] = out[c].fillna("(area)")
out["Date"] = out.Date.fillna("")
out["Bite_n"] = out.Part.eq("Bite").map({True: 1, False: None})
for c in ("Year_no", "Bite_n", "People", "Area_bites", "Day_n", "Age_no"):
    out[c] = out[c].astype("Int64")
out.to_csv(CLEAN / "dogbites.csv", index=False)
if __name__ == "__main__":
    q = out[out.Part == "Bite"]
    print(len(q), q.Breed.value_counts().to_dict(), q.Breed_kind.value_counts().to_dict(), q.Age_band.value_counts().to_dict(), q.Zip_known.value_counts().to_dict())
    print("other breeds", q[q.Breed == "Other breed"].Breed_reported.str.upper().value_counts().head(15).to_dict())
    print("mixed", q[q.Breed == "Other mixed dog"].Breed_reported.str.upper().value_counts().head(8).to_dict())
    print("texts", d.breed[d.breed.str.strip() != ""].str.strip().str.upper().nunique(), "unparsed ages", (age.isna() & d.age.ne("")).sum())
    print(ar.sort_values("Rate").iloc[[0, 1, 2, -8, -7, -6, -5, -4, -3, -2, -1]], ar.Rate_band.value_counts().to_dict(), ar.isna().sum().to_dict())
    print(q.groupby(["Borough", "Zip_known"]).size().unstack())
    print((q.groupby("Breed").apply(lambda g: pd.Series({"n": len(g), "2015": (g.Year_no == 2015).sum(), "2025": (g.Year_no == 2025).sum(), "male": (g.Sex == "Male").sum() / g.Sex.ne("Not known").sum(), "young": (g.Age_years < 1).sum() / g.Age_years.notna().sum(), "med": g.Age_years.median(), "summer": (g.Season == "3 Summer").mean()}), include_groups=False)).sort_values("n").round(2))
    print(q.groupby("Year_no").Breed_kind.value_counts(normalize=True).unstack().round(3), q[q.Sex != "Not known"].groupby("Age_band").Sex.apply(lambda s: (s == "Male").mean()))
    print(q[q.Age_years.notna()].Age_years.apply(int).value_counts().sort_index().to_dict())
    print(pd.crosstab(q.Borough, q.Breed_kind, normalize="index").round(3))
