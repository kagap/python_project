"""Round 23: the clean table of the famous dead. python -I prep_FamousPeople.py RAW_DIR CLEAN_DIR"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from prep_AncientPlaces import R, countries

RAW, CLEAN = Path(sys.argv[1]), Path(sys.argv[2])
FIELD = {"1 Power and war": "POLITICIAN,NOBLEMAN,MILITARY PERSONNEL,COMPANION,DIPLOMAT,JUDGE,LAWYER,PUBLIC WORKER", "2 Faith": "RELIGIOUS FIGURE",
         "3 Arts and stage": "WRITER,PAINTER,COMPOSER,SCULPTOR,ARCHITECT,MUSICIAN,SINGER,ACTOR,FILM DIRECTOR,CONDUCTOR,DANCER,ARTIST,PHOTOGRAPHER,COMIC ARTIST,DESIGNER,COMEDIAN,FASHION DESIGNER,PRODUCER,MODEL,PRESENTER,CELEBRITY,PORNOGRAPHIC ACTOR,CRITIC,MAGICIAN,JOURNALIST,YOUTUBER,GAME DESIGNER",
         "5 Sport and games": "SOCCER PLAYER,ATHLETE,BASKETBALL PLAYER,CYCLIST,TENNIS PLAYER,SWIMMER,WRESTLER,RACING DRIVER,SKIER,HOCKEY PLAYER,BOXER,GYMNAST,HANDBALL PLAYER,SKATER,COACH,FENCER,VOLLEYBALL PLAYER,BADMINTON PLAYER,MARTIAL ARTS,REFEREE,RUGBY PLAYER,CRICKETER,TABLE TENNIS PLAYER,BASEBALL PLAYER,GOLFER,SNOOKER,AMERICAN FOOTBALL PLAYER,MOUNTAINEER,CHESS PLAYER,BULLFIGHTER,GO PLAYER,POKER PLAYER,GAMER"}
OF = {x: k for k, v in FIELD.items() for x in v.split(",")}
ERAS = [(-9999, -501, "01 Before 500 BC"), (-500, -1, "02 500 to 1 BC"), (1, 499, "03 1 to 499"), (500, 999, "04 500 to 999"), (1000, 1399, "05 1000 to 1399"), (1400, 1599, "06 1400 to 1599"), (1600, 1699, "07 1600s"), (1700, 1799, "08 1700s"), (1800, 1849, "09 1800 to 1849"), (1850, 1899, "10 1850 to 1899"), (1900, 1949, "11 1900 to 1949"), (1950, 2030, "12 Since 1950")]
C = 2.5                                     # size of a dot of the map in degrees


def load():
    p = pd.read_csv(RAW / "FamousPeople/person_2025_update.csv.bz2", low_memory=False)
    dead = ~p.alive | p.birthyear.lt(1900)                                  # some people of the past are marked as living
    sure = p.deathyear.notna() | p.birthyear.lt(1900)                       # no year of death and born after 1900 or never dated: left out, they may be alive
    print("all", len(p), "marked dead", (~p.alive).sum(), "old but marked living", (p.alive & p.birthyear.lt(1900)).sum(), "left out", (dead & ~sure).sum())
    return p[dead & sure].copy()


if __name__ == "__main__":
    d = load()
    grid, names = countries(RAW / "AncientPlaces", "CONTINENT")

    def continent(lon, lat):
        c, r = int((lon + 180) * R), int((90 - lat) * R)
        for k in range(0, R + 1):
            w = grid[max(0, r - k):r + k + 1, max(0, c - k):c + k + 1]
            if w.any():
                return names[np.bincount(w[w > 0]).argmax() - 1]
        return "Not given"

    known = d.bplace_lat.notna()
    d["Continent"] = [continent(x, y) if k else "Not given" for x, y, k in zip(d.bplace_lon, d.bplace_lat, known)]
    d.loc[d.deathyear > 2026, "deathyear"] = np.nan                         # one wrong date in the source
    d["Era"] = "13 Not known"
    for a, b, t in ERAS:
        d.loc[d.birthyear.between(a, b), "Era"] = t
    job = d.occupation.str.capitalize().replace({"Pornographic actor": "Adult film actor", "Soccer player": "Footballer"})
    city = lambda s: s.replace({"Constantinople": "Istanbul"}).fillna("Not given")
    who = pd.DataFrame({"Part": "A life", "Person": d["name"], "Occupation": job, "Field": d.occupation.map(OF).fillna("4 Science and ideas"), "Era": d.Era, "Gender": d.gender.map({"F": "Woman", "M": "Man"}).fillna("Not given"), "Born": d.birthyear, "Died": d.deathyear,
                        "Birthplace": city(d.bplace_name), "Country_today": d.bplace_country.fillna("Not given"), "Continent": d.Continent, "Languages_n": d.l, "Since_1800": d.birthyear.ge(1800).map({True: "Since 1800", False: "Before 1800"}).where(d.birthyear.notna(), "Not known"), "Century_start": (d.birthyear // 100 * 100)})
    m = d[d.deathyear.ge(1800) & d.bplace_name.notna() & d.dplace_name.notna()]
    b, e = city(m.bplace_name).value_counts(), city(m.dplace_name).value_counts()
    town = pd.concat([b, e], axis=1, keys=["Born_n", "Died_n"]).fillna(0).astype(int)
    town = town[town.sum(axis=1) >= 40].rename_axis("City").reset_index().assign(Part="City")
    k = d[known]
    g = k.groupby([(k.bplace_lon // C), (k.bplace_lat // C)]).size().rename_axis(["a", "b"]).reset_index(name="People_n")
    dot = pd.DataFrame({"Part": "Dot", "Cell": [f"Dot {i + 1}" for i in range(len(g))], "Cell_lon": (g.a + .5) * C, "Cell_lat": (g.b + .5) * C, "People_n": g.People_n, "Band": pd.cut(g.People_n, [0, 4, 24, 199, 9999], labels=["1 to 4", "5 to 24", "25 to 199", "200 or more"]).astype(str)})
    t = pd.concat([who, town, dot])
    for c in ("Person", "Occupation", "Field", "Era", "Gender", "Birthplace", "Country_today", "Continent", "City", "Cell", "Band", "Since_1800"):
        t[c] = t[c].fillna("(all)")
    for c in ("Born", "Died", "Languages_n", "Century_start", "Born_n", "Died_n", "People_n"):
        t[c] = t[c].astype("Int64")
    t.to_csv(CLEAN / "people.csv", index=False)
    print(len(t), t.Part.value_counts().to_dict(), len(m))
    print(who.Continent.value_counts().to_dict(), known.sum())
    print((who.Gender.value_counts()).to_dict(), who.Born.ge(1800).sum(), who.Born.isna().sum(), who.Born.min(), who.Born.max(), who.Died.max())
    f = who.groupby("Occupation").Gender.agg([lambda s: (s == "Woman").mean(), "size"]); f.columns = ["f", "n"]; print(f[f.f > .4].sort_values("f").to_string())
    print(who[who.Occupation.eq("Companion")].nlargest(25, "Languages_n")[["Person", "Gender"]].values.tolist())
    print(town.nlargest(16, "Died_n").to_string()); print(who.nlargest(12, "Languages_n")[["Person", "Languages_n"]]); print(who.Century_start.value_counts().sort_index().tail(32).to_dict()); print(dot.Band.value_counts())
    x = pd.crosstab(who.Era, who.Field, normalize="index").mul(100).round(1); print(x.to_string())
