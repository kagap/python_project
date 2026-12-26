"""Round 22: the clean table of the Swiss stations. python -I prep_SwissStations.py RAW_DIR CLEAN_DIR"""
import sys
from itertools import product
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "SwissStations", Path(sys.argv[2])
read = lambda n: pd.read_csv(RAW / f"{n}.csv", sep=";", encoding="utf-8-sig")
CANTON = dict(AG="Aargau", AI="Appenzell Innerrhoden", AR="Appenzell Ausserrhoden", BE="Bern", BL="Basel-Landschaft", BS="Basel-Stadt", FR="Fribourg", GE="Geneva", GL="Glarus", GR="Graubünden", JU="Jura", LU="Lucerne", NE="Neuchâtel", NW="Nidwalden", OW="Obwalden", SG="St. Gallen",
              SH="Schaffhausen", SO="Solothurn", SZ="Schwyz", TG="Thurgau", TI="Ticino", UR="Uri", VD="Vaud", VS="Valais", ZG="Zug", ZH="Zürich", Ausland="Abroad")
TYPE = ["1 Work trains: weekend under 60%", "2 Weekend 60% to 80%", "3 Weekend 80% to 100%", "4 Leisure trains: weekend over 100%", "5 Small stop under 200 a day"]
SIZE = [(1000, "1 Under 1,000"), (5000, "2 1,000 to 4,999"), (20000, "3 5,000 to 19,999"), (50000, "4 20,000 to 49,999"), (10 ** 9, "5 50,000 or more")]
DAYS = "1 Monday,2 Tuesday,3 Wednesday,4 Thursday,5 Friday,6 Saturday,7 Sunday".split(",")

d = read("passagierfrequenz")
d.columns = ["code", "uic", "Station", "Canton", "Owner", "Year_no", "Day_n", "Work_n", "Free_n"] + list(d.columns[9:])
last = d.sort_values("Year_no").groupby("uic").last()                       # one name for each station: the latest
d["Station"], d["Canton"] = d.uic.map(last.Station), d.uic.map(last.Canton).map(CANTON)
assert d.Canton.notna().all() and last.Station.is_unique
geo = last.geopos.str.split(",", expand=True).astype(float)
d["Lat"], d["Lon"] = d.uic.map(geo[0]).round(4), d.uic.map(geo[1]).round(4)
n = d.groupby("uic").Year_no.nunique()
d["Same"] = d.uic.map(n).eq(5).map({True: "In all five years", False: "Not in all years"})


def kind(w, f, t):
    if t < 200:
        return TYPE[4]
    r = f / w
    return TYPE[0] if r < .6 else TYPE[1] if r < .8 else TYPE[2] if r <= 1 else TYPE[3]


new = d[d.Year_no == 2025].set_index("uic")
typ = pd.Series([kind(*v) for v in zip(new.Work_n, new.Free_n, new.Day_n)], new.index)
siz = new.Day_n.map(lambda v: next(s for lim, s in SIZE if v < lim))
d["Weekend_type"], d["Size_class"] = d.uic.map(typ).fillna("Not in 2025"), d.uic.map(siz).fillna("Not in 2025")
NAMED = ["Zürich HB", "Bern", "Basel SBB", "Lausanne", "Genève", "Luzern", "St. Gallen", "Lugano", "Chur", "Zermatt", "St. Moritz", "Brig", "Bellinzona", "Interlaken Ost"]
sp = ["\u2009", "\u2006", "\u200a", "\u2008", "\u2005"]                                     # different blanks: the dots of the map need a label each, but no text
blank = iter("\u00a0" + "".join(p) + "\u00a0" for p in product(sp, repeat=5))
d["Point"] = d.Station.map({s: s if s in NAMED else next(blank) for s in d.Station.unique()})
d["Part"] = "Station"
u = read("anzahl-sbb-bahnhofbenutzer")
u = u[u.unite.eq("DP/jour") & u.anzahl_bahnhofbenutzer.gt(0) & u.jahr.ge(2015)]
full = u.groupby("bahnhof_gare_stazione").jahr.nunique()
u = u[u.bahnhof_gare_stazione.isin(full[full == 11].index)]
users = pd.DataFrame({"Part": "Users", "Station": u.bahnhof_gare_stazione, "Year_no": u.jahr, "Users_n": u.anzahl_bahnhofbenutzer})
print("users: stations with all 11 years", users.Station.nunique(), sorted(users.Station.unique()))
name = lambda s: s.replace({"Renens": "Renens VD"})
h = read("anzahl-sbb-bahnhofbenutzer-tagesverlauf")
h = h[h.jahr_annee_anno_year.eq(2025) & h.uhrzeit.notna()]
hours = pd.DataFrame({"Part": "Hours", "Station": name(h.bahnhof_gare_stazione_station), "Hour_no": h.uhrzeit, "Share": h.prozentsatz / 100})
w = read("anzahl-sbb-bahnhofbenutzer-wochentag")
w = w[w.jahr_annee_anno_year.eq(2025)]
week = pd.DataFrame({"Part": "Weekdays", "Station": name(w.bahnhof_gare_stazione_station), "Weekday": w.wochentag.str[0].astype(int).map(lambda i: DAYS[i - 1]), "Share": w.prozentsatz / 100})
print("sums", hours.groupby("Station").Share.sum().agg(["min", "max"]).tolist(), week.groupby("Station").Share.sum().agg(["min", "max"]).tolist())
t = pd.concat([d[["Part", "Station", "Point", "Canton", "Owner", "Year_no", "Day_n", "Work_n", "Free_n", "Lat", "Lon", "Same", "Weekend_type", "Size_class"]], users, hours, week])
t["Weekend_type"] = t.Weekend_type.fillna(t.Station.map(dict(zip(new.Station, typ)))).fillna("(all)")
t["Canton"] = t.Canton.fillna(t.Station.map(dict(zip(last.Station, last.Canton.map(CANTON)))))
t["Hour_text"] = t.Hour_no.map(lambda v: f"{int(v):02d}h" if v == v else "(all)")
for c in ("Point", "Canton", "Owner", "Same", "Size_class", "Weekday"):
    t[c] = t[c].fillna("(all)")
for c in ("Year_no", "Day_n", "Work_n", "Free_n", "Users_n", "Hour_no"):
    t[c] = t[c].astype("Int64")
t.to_csv(CLEAN / "swissstations.csv", index=False)
print(len(t), typ.value_counts().to_dict(), siz.value_counts().to_dict(), t.isna().sum().to_dict(), sorted(set(t[t.Part != "Station"].Station) - set(d.Station)))
