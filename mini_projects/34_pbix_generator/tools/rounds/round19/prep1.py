"""Round 19, part 1: dinosaurs, aurora, squirrels, lotto, languages, electric cars. python -I prep1.py RAW OUT name ..."""
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def save(x, name):
    x.to_csv(OUT / name, index=False, encoding="utf-8", lineterminator="\n", date_format="%Y-%m-%d")
    print(name, x.shape, list(x.columns), flush=True)


def cut(s, b, l, none="Not known"):
    return pd.cut(s, b, labels=l).astype(object).fillna(none)


def names():
    d = {c["iso2"]: c["title"] for c in json.load(open(RAW / "countries/countries.json", encoding="utf-8"))}
    d.update({"GB": "United Kingdom", "UK": "United Kingdom", "US": "United States", "RU": "Russia", "KR": "South Korea", "KP": "North Korea", "TZ": "Tanzania", "IR": "Iran", "VN": "Vietnam", "LA": "Laos", "BO": "Bolivia", "VE": "Venezuela", "CD": "DR Congo", "CG": "Congo", "MD": "Moldova", "SY": "Syria", "TR": "Turkey", "TW": "Taiwan", "CZ": "Czechia", "AQ": "Antarctica", "MK": "North Macedonia", "NL": "Netherlands", "CI": "Ivory Coast", "BN": "Brunei"})
    return d


def grid(x, step):
    a, o = (np.floor(x.Lat / step) * step + step / 2).round(2), (np.floor(x.Lon / step) * step + step / 2).round(2)
    return np.where(x.Lat.notna() & x.Lon.notna(), a.astype(str) + " / " + o.astype(str), "No place")


def dinosaurs():
    d = pd.read_csv(RAW / "dinosaurs/occ.csv", low_memory=False)
    grp = {}
    for g in ("Theropoda", "Sauropodomorpha", "Ornithopoda", "Ceratopsia", "Thyreophora", "Pachycephalosauria"):
        grp.update(dict.fromkeys(pd.read_csv(RAW / f"dinosaurs/{g}.csv", usecols=["occurrence_no"]).occurrence_no, g))
    nice = {"Theropoda": "1 Theropods", "Sauropodomorpha": "2 Long-necks", "Ornithopoda": "3 Ornithopods", "Ceratopsia": "6 Horned", "Thyreophora": "5 Armoured", "Pachycephalosauria": "7 Dome-heads"}
    d["Group"] = d.occurrence_no.map(grp).map(nice).fillna("4 Other or uncertain")
    birds = set(pd.read_csv(RAW / "dinosaurs/Avialae.csv", usecols=["occurrence_no"]).occurrence_no)
    d = d[(d["class"] != "Aves") & ~d.occurrence_no.isin(birds) & (d.min_ma >= 65.9) & (d.max_ma <= 252)].drop_duplicates("occurrence_no")      # only the dinosaurs of the Mesozoic, without birds
    mid = (d.max_ma + d.min_ma) / 2
    fl = d["flags"].fillna("")
    gen = d.genus.where(d.genus.notna(), "Not named to genus")
    x = pd.DataFrame({"Find_no": d.occurrence_no, "Dinosaur": gen, "Species_name": d.accepted_name.where(d.accepted_rank.isin(["species", "subspecies"]), "Not named to species"), "Group": d.Group,
                      "Family": d.family.replace("NO_FAMILY_SPECIFIED", np.nan).fillna("Not stated"), "Evidence": np.select([fl.str.contains("I"), fl.str.contains("F")], ["Footprints", "Eggs and other traces"], "Bones and teeth"),
                      "Site_no": d.collection_no, "Country": d.cc.map(names()).fillna("Not known"), "State": d.state.fillna("Not known"), "Age_mln": mid.round(1), "Oldest_ma": d.max_ma, "Youngest_ma": d.min_ma,
                      "Period": np.select([mid > 201.4, mid > 143.1], ["1 Triassic", "2 Jurassic"], "3 Cretaceous"),
                      "Age_band": pd.cut(mid, [60, 80, 100, 120, 140, 160, 180, 200, 220, 260], labels=["9 Under 80", "8 80 to 100", "7 100 to 120", "6 120 to 140", "5 140 to 160", "4 160 to 180", "3 180 to 200", "2 200 to 220", "1 Over 220"]).astype(str),
                      "Stage": d.early_interval, "Lon": d.lng.round(2), "Lat": d.lat.round(2)})
    x["Cell"] = grid(x, 1.5)
    x["State_name"] = np.where(x.State == "Not known", "Not known", x.State + ", " + x.Country)
    x["Genus_flag"] = d.genus.notna().astype(int).values
    for c in ("Group", "Evidence", "Period", "Country", "Dinosaur", "Family", "Age_band"):
        print(c, x[c].value_counts().head(16).to_dict())
    for g in x.Group.unique():
        print(g, x[(x.Group == g) & (x.Evidence == "Bones and teeth")].Dinosaur.value_counts().head(6).to_dict())
    save(x, "dinosaurs.csv")


def aurora():
    d = pd.read_csv(RAW / "aurora/kp.txt", sep=r"\s+", comment="#", header=None, names=["y", "m", "d", "h", "hm", "a", "b", "kp", "ap", "D"])
    d = d[d.kp >= 0]
    d["Date"] = pd.to_datetime(d[["y", "m", "d"]].rename(columns={"y": "year", "m": "month", "d": "day"}))
    d["storm"] = d.kp >= 4.99
    g = d.groupby("Date").agg(Kp_max=("kp", "max"), Ap_mean=("ap", "mean"), Storm_windows=("storm", "sum"), Windows=("kp", "size")).reset_index()
    x = g.assign(Ap_mean=g.Ap_mean.round(1), Kp_max=g.Kp_max.round(2))
    k = x.Kp_max
    x["Level"] = np.select([k > 8.99, k > 7.99, k > 6.99, k > 5.99, k > 4.99, k > 3.99], ["7 G5 extreme", "6 G4 severe", "5 G3 strong", "4 G2 moderate", "3 G1 minor", "2 Active"], "1 Quiet")
    x["Storm_flag"], x["Big_flag"], x["Extreme_flag"] = (k > 4.99).astype(int), (k > 6.99).astype(int), (k > 8.99).astype(int)
    x["Month_name"], x["Decade_text"] = x.Date.dt.month.map(lambda m: f"{m:02d} {MON[m - 1]}"), (x.Date.dt.year // 10 * 10).astype(str) + "s"
    x["Season_kind"] = np.where(x.Date.dt.month.isin([3, 4, 9, 10]), "Around the equinoxes", np.where(x.Date.dt.month.isin([6, 7, 12, 1]), "Around the solstices", "In between"))
    x["Day_text"], x["In_year"] = x.Date.dt.strftime("%Y-%m-%d"), x.Date.dt.year.astype(str)
    print(x.Level.value_counts().to_dict(), x.groupby("Month_name").Storm_flag.mean().round(3).to_dict(), x.nlargest(12, "Ap_mean")[["Day_text", "Kp_max", "Ap_mean"]].values.tolist(), x.Windows.value_counts().to_dict())
    print(x.groupby(x.Date.dt.year).Storm_flag.sum().nlargest(6).to_dict(), x.groupby(x.Date.dt.year).Storm_flag.sum().nsmallest(6).to_dict(), x.groupby(x.Date.dt.year).Storm_flag.sum().tail(4).to_dict())
    save(x, "aurora.csv")


def squirrels():
    d = pd.read_csv(RAW / "squirrels/squirrels.csv")
    d = d.drop_duplicates()
    hl = d.highlight_fur_color.fillna("")
    doing = {"Foraging": d.foraging, "Eating": d.eating, "Running": d.running, "Climbing": d.climbing, "Chasing": d.chasing}
    act = pd.concat([pd.Series(np.where(v, k, "")) for k, v in doing.items()], axis=1).apply(lambda r: ", ".join(a for a in r if a) or "Something else", axis=1)
    ab = pd.to_numeric(d.above_ground_sighter, errors="coerce")
    n = d.hectare.str[:2].astype(int)
    x = pd.DataFrame({"Date": pd.to_datetime(d.date.astype(str), format="%m%d%Y"), "Squirrel": d.unique_squirrel_id, "Fur": d.primary_fur_color.fillna("Not noted"), "Highlights": np.where(hl == "", "None noted", hl), "Age_group": d.age.replace("?", np.nan).fillna("Not noted"),
                      "Shift_name": d["shift"].map({"AM": "Morning", "PM": "Afternoon"}), "Place": d.location.map({"Ground Plane": "On the ground", "Above Ground": "Up in a tree or above"}).fillna("Not noted"), "Doing": act, "Height_ft": ab,
                      "Mood": np.select([d.approaches, d.runs_from, d.indifferent], ["Comes closer", "Runs away", "Does not care"], "Not noted"), "Note_text": d.other_activities.fillna("").str.strip().str.slice(0, 90), "Contact_text": d.other_interactions.fillna("").str.strip().str.slice(0, 90),
                      "Part_of_park": pd.cut(n, [0, 11, 21, 32, 42], labels=["1 South", "2 Middle south", "3 Middle north", "4 North"]).astype(str), "Hectare": d.hectare, "Lon": d.x.round(5), "Lat": d.y.round(5)})
    for k, v in {**doing, "Tail_flag": d.tail_flags, "Tail_twitch": d.tail_twitches, "Kuk": d.kuks, "Quaa": d.quaas, "Moan": d.moans}.items():
        x[k + "_n"] = v.astype(int)
    # the park turned on its side: metres from the south end and from the west edge
    kx, ky = (d.x + 73.9815) * 111320 * np.cos(np.radians(40.782)), (d.y - 40.7681) * 110950
    b = np.radians(28.9)
    x["Along_m"], x["Across_m"] = (kx * np.sin(b) + ky * np.cos(b)).round(), (ky * np.sin(b) - kx * np.cos(b)).round()
    x["Spot"] = [f"{s} #{i}" for i, s in enumerate(x.Squirrel)]
    print(x[["Along_m", "Across_m"]].describe().round().to_dict())
    x["Voice_n"] = (d.kuks | d.quaas | d.moans).astype(int)
    print(x.Mood.value_counts().to_dict(), x.groupby("Fur")[["Foraging_n", "Eating_n", "Running_n", "Climbing_n", "Chasing_n"]].mean().round(3).to_dict("index"), x.groupby("Part_of_park").Fur.value_counts(normalize=True).round(3).to_dict())
    print(pd.crosstab(x.Fur, x.Mood, normalize="index").round(3).to_dict("index"), ab.max(), x.Doing.value_counts().head(12).to_dict(), x.Note_text[x.Note_text != ""].sample(12, random_state=1).tolist())
    save(x, "squirrels.csv")


def lotto():
    p, m = pd.read_csv(RAW / "lotto/powerball.csv"), pd.read_csv(RAW / "lotto/mega.csv")
    rows = []
    for game, d in (("Powerball", p), ("Mega Millions", m)):
        d = d.drop_duplicates("draw_date")
        for r in d.itertuples():
            b = [int(v) for v in r.winning_numbers.split()]
            w, s = (b[:5], b[5]) if game == "Powerball" else (b, int(r.mega_ball))
            assert len(w) == 5 and len(set(w)) == 5
            t = pd.Timestamp(r.draw_date)
            now = t >= pd.Timestamp("2015-10-07" if game == "Powerball" else "2017-10-31")
            for i, v in enumerate(sorted(w) + [s]):
                rows.append((t, game, "White ball" if i < 5 else "Coloured ball", v, now, sum(w), len([q for q in w if q % 2]), int(any(b - a == 1 for a, b in zip(sorted(w), sorted(w)[1:]))), " ".join(f"{q:02d}" for q in sorted(w)) + f" + {s:02d}", i == 0))
    x = pd.DataFrame(rows, columns=["Date", "Game", "Ball_kind", "Number", "Now", "Sum_white", "Odd_white", "Pair", "Drawn", "first"])
    x["Ball"] = x.Number.map(lambda v: f"#{v:02d}")
    x["Tens"] = x.Number.map(lambda v: "1 1 to 9" if v < 10 else f"{v // 10 + 1} {v // 10 * 10} to {v // 10 * 10 + 9}")
    x["Tens_band"] = x.Tens                                                      # a second heat map on one page needs its own column
    x["Rules"] = np.where(x.Now, "Today's ranges", "Older ranges")
    x["Weekday"] = x.Date.dt.dayofweek.map(lambda i: f"{i + 1} {WD[i]}")
    x["Draw_flag"] = x["first"].astype(int)
    x["Odd_flag"], x["Year_text"] = x.Number % 2, x.Date.dt.year.astype(str)
    x["Range_max"] = np.where(~x.Now, 0, np.where(x.Ball_kind == "White ball", np.where(x.Game == "Powerball", 69, 70), np.where(x.Game == "Powerball", 26, 25)))
    x["Set_name"] = x.Game + np.where(x.Ball_kind == "White ball", ", white, ", ", coloured, ") + np.where(x.Now, "today", "older")
    x["Sum_band"] = cut(x.Sum_white, [0, 99, 129, 159, 189, 219, 400], ["1 Under 100", "2 100 to 129", "3 130 to 159", "4 160 to 189", "5 190 to 219", "6 220 or more"])
    x["Odd_text"] = x.Odd_white.map(lambda v: f"{v} odd")
    c = x[x.Now].groupby(["Game", "Ball_kind", "Number"]).size()
    for g in ("Powerball", "Mega Millions"):
        n = x[(x.Game == g) & x.Now].Draw_flag.sum()
        for k in ("White ball", "Coloured ball"):
            q = c[g][k]
            e = q.sum() / q.index.max()
            print(g, k, "draws", n, "range", q.index.min(), q.index.max(), "expected", round(e, 1), "chi2/df", round(((q - e) ** 2 / e).sum() / (len(q) - 1), 2), q.nlargest(5).to_dict(), q.nsmallest(5).to_dict())
        a = x[(x.Game == g) & (x["first"])]
        print(a.Pair.mean().round(3), a[a.Now].Pair.mean().round(3), a.Drawn.duplicated().sum(), a.Date.min(), a.Date.max(), a.Weekday.value_counts().to_dict())
    save(x.drop(columns=["Now", "first"]), "lotto.csv")


def languages():
    l = pd.read_csv(zipfile.ZipFile(RAW / "languages/languoid.zip").open("languoid.csv"), keep_default_na=False)
    g = pd.read_csv(RAW / "languages/geo.csv", keep_default_na=False).set_index("glottocode")
    nm = l.set_index("id").name
    d = l[(l.level == "language") & (l.bookkeeping.astype(str) != "True")]
    fam = d.family_id.map(nm).fillna("Isolate")
    odd = {"Sign Language": "Sign language", "Pidgin": "Pidgin", "Mixed Language": "Mixed language", "Artificial Language": "Artificial language", "Speech Register": "Speech register", "Unclassifiable": "Unclassified", "Unattested": "Unclassified"}
    kind = fam.map(odd).fillna("Spoken language")
    fam = np.where(kind == "Spoken language", fam, np.where(fam == "Isolate", "Isolate", "Outside the families"))
    n = pd.Series(fam).value_counts()
    big = [f for f in n.index if f not in ("Isolate", "Outside the families")][:9]
    dia = pd.to_numeric(d.child_dialect_count)
    x = pd.DataFrame({"Id": d.id, "Language": d.name, "Family": fam, "Kind": kind, "Area": d.id.map(g.macroarea).replace("", np.nan).fillna("Not stated"), "Dialects_count": dia, "Iso_code": d.iso639P3code.replace("", "None"),
                      "Lon": pd.to_numeric(d.id.map(g.longitude), errors="coerce").round(2), "Lat": pd.to_numeric(d.id.map(g.latitude), errors="coerce").round(2), "cc": d.country_ids})
    x["Family_colour"] = np.where(x.Family.isin(big), x.Family, np.where(x.Family == "Isolate", "Isolate", "Another family"))
    x["Family_size"] = x.Family.map(n)
    x["Size_band"] = np.where(x.Family == "Outside the families", "Outside the families", np.where(x.Family == "Isolate", "1 One language alone", cut(x.Family_size, [0, 5, 20, 100, 400, 9999], ["2 Family of 2 to 5", "3 6 to 20", "4 21 to 100", "5 101 to 400", "6 Over 400"])))
    x["Dialect_band"] = cut(x.Dialects_count, [-1, 0, 1, 5, 20, 9999], ["1 None listed", "2 One", "3 2 to 5", "4 6 to 20", "5 Over 20"])
    x["Lat_band"] = cut(x.Lat, [-60, -30, -20, -10, 0, 10, 20, 30, 40, 50, 60, 85], ["01 South of 30 S", "02 30 to 20 S", "03 20 to 10 S", "04 10 S to 0", "05 0 to 10 N", "06 10 to 20 N", "07 20 to 30 N", "08 30 to 40 N", "09 40 to 50 N", "10 50 to 60 N", "11 North of 60 N"])
    x["Cell"] = grid(x, 1.0)
    cn = names()
    x["cc"] = x.cc.str.split(r"[ ;,]+")
    x["Countries_count"] = x.cc.map(lambda q: len([c for c in q if c]))
    x["First_row"] = 1
    e = x.explode("cc")
    e["First_row"] = (~e.Id.duplicated()).astype(int)
    e["Country"] = e.cc.map(cn).fillna("Not stated")
    print("no name for", set(e.cc[e.Country == "Not stated"]), big, "n", len(x), "families", len(n) - 2)
    for c in ("Kind", "Area", "Size_band", "Dialect_band", "Lat_band"):
        print(c, x[c].value_counts().to_dict())
    print(e.Country.value_counts().head(15).to_dict(), x.nlargest(6, "Countries_count")[["Language", "Countries_count"]].values.tolist(), x.nlargest(6, "Dialects_count")[["Language", "Dialects_count"]].values.tolist(), (x.Lat.abs() < 20).sum() / x.Lat.notna().sum())
    save(e.drop(columns="cc"), "languages.csv")


def electric():
    d = pd.read_csv(RAW / "electric/ev.csv", low_memory=False)
    d = d[d.state == "WA"]
    up = {"BMW": "BMW", "GMC": "GMC", "MINI": "Mini", "FIAT": "Fiat", "BYD": "BYD", "TH!NK": "Think", "SMART": "Smart"}
    mk = d.make.map(lambda s: up.get(s, s.title()))
    top = list(mk.value_counts().index[:9])
    r = d.electric_range.fillna(0)
    x = pd.DataFrame({"County": d.county.fillna("Not stated"), "City": d.city.fillna("Not stated"), "Model_year": d.model_year, "Make": mk, "Model": mk + " " + d.model.fillna("not stated").str.replace(" (PHEV)", "", regex=False).map(lambda m: " ".join(w if any(c.isdigit() for c in w) or w in ("EV", "EUV", "PHEV", "GT", "SUV", "CT", "C-MAX") else w.title() for w in m.split())),
                      "Make_colour": mk.where(mk.isin(top), "Another make"), "Kind": d.ev_type.map(lambda s: "Battery only" if "BEV" in s else "Plug-in hybrid"), "Range_miles": r})
    x["Model"] = x.Model.str.replace(r"^BMW I(?=[3-9X])", "BMW i", regex=True).str.replace("Polestar Polestar", "Polestar", regex=False).str.replace("BZ4X", "bZ4X", regex=False)
    g = x.groupby(list(x.columns)).size().rename("Cars_count").reset_index()
    g["Range_cars"] = np.where(g.Range_miles > 0, g.Cars_count, 0)
    g["Range_sum"] = g.Range_miles * g.Cars_count
    g["Range_band"] = np.where(g.Range_miles == 0, "Not researched", cut(g.Range_miles, [0, 30, 60, 100, 200, 250, 999], ["1 Up to 30 miles", "2 31 to 60", "3 61 to 100", "4 101 to 200", "5 201 to 250", "6 Over 250"]))
    print(top, mk.nunique(), x.Model.nunique(), g.Cars_count.sum(), x[x.Range_miles > 0].groupby("Model_year").size().to_dict(), x.Range_miles[x.Range_miles > 0].groupby(x.Kind).describe().to_dict("index"))
    print((x.Make == "Tesla").groupby(x.Model_year).mean().round(3).to_dict(), x.Model.value_counts().head(14).to_dict())
    save(g, "electric.csv")


if __name__ == "__main__":
    for q in sys.argv[3:]:
        print("=====", q)
        globals()[q]()
