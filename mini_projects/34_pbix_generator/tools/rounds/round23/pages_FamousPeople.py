"""Round 23: the famous dead of Pantheon."""
import pandas as pd
from pages1 import ch
from pages2 import rank

INK, RED, GREY, LIGHT = "#1A1815", "#B3261E", "#6E675C", "#B9B09D"
FIELD = {"1 Power and war": INK, "2 Faith": GREY, "3 Arts and stage": LIGHT, "4 Science and ideas": "#8C8474", "5 Sport and games": RED}
BAND = {"1 to 4": LIGHT, "5 to 24": "#857C6C", "25 to 199": INK, "200 or more": RED}
SKIP = ("12 Since 1950", "13 Not known")


def pages(clean):
    d = pd.read_csv(clean / "people.csv", low_memory=False, keep_default_na=False)
    a = d[d.Part == "A life"]
    eras = [e for e in sorted(a.Era.unique()) if e not in SKIP]
    c = d[d.Part == "City"].assign(n=lambda x: x.Died_n.astype(int))
    towns = list(c.nlargest(10, "n").City)
    big = a.Occupation.value_counts()
    share = a.assign(w=a.Gender.eq("Woman")).groupby("Occupation").w.mean()[big[big >= 400].index].sort_values(ascending=False)
    jobs = list(share.index)
    top = list(a.assign(n=a.Languages_n.astype(int)).nlargest(12, "n").Person)
    text = lambda t, **q: dict(kind="text", text=t, **q)
    life = ["Part", ["A life"]]
    return [
        dict(key="front", tab="Front page", free=[
            [240, 330, 712, 360, ch("columnChart", "Century_start", "Lives", "", series="Since_1800", colors=["Since_1800", {"Before 1800": INK, "Since 1800": RED}], legend=False, filter=life, years=[-1050, 1950], labels=False, sort=["c", "Century_start", "Ascending"])],
            [242, 356, 420, 110, text("Each column holds a hundred years of\nbirths, from 1000 BC to the 1900s.\nThe younger the century, the more\nof its people are on the list.", size=18)],
            [968, 206, 284, 486, dict(rank(["Person"], ["Languages"], "Languages", "", filter=life, also=["Person", top]), size=17)]]),
        dict(key="fields", tab="Trades", free=[
            [240, 152, 1010, 540, ch("hundredPercentStackedColumnChart", "Era", "Lives", "", series="Field", filter=["Era", eras], also=["Part", ["A life"]], colors=["Field", FIELD], labels=False, sort=["c", "Era", "Ascending"])],
            [30, 306, 192, 134, text("Before 500 BC, 80% of\nthe names held power.\nOf those born in 1900\nto 1949, one in four is\na sports star.", size=16)]]),
        dict(key="towns", tab="Cradle and grave", free=[
            [482, 44, 768, 600, ch("clusteredBarChart", "City", ["Born there", "Died there"], "Famous people born (black) and died (red) in the city, deaths since 1800", sort=["m", "Died there", "Descending"], filter=["City", towns], units=1)],
            [490, 648, 756, 44, text("Paris still wins: 699 were born there and 1,422 died there.", size=17, italic=True)]]),
        dict(key="world", tab="The world", free=[
            [236, 100, 1016, 548, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Band", title="", ranges=[[-128, 156], [-50, 72]], colors=BAND, filter=["Part", ["Dot"]], axes=False, legend=False)],
            [32, 112, 190, 80, dict(kind="kpi", m="Born in Europe", size=78, color=RED, font="Georgia", label=False)],
            [30, 200, 194, 230, text("of the famous dead with\na known birthplace were\nborn in Europe. Asia has\n13%, Africa 3%. The list\ncounts Wikipedia pages,\nso it shows who writes\nas much as who lived.", size=15)]]),
        dict(key="women", tab="Women", free=[
            [246, 200, 430, 200, dict(kind="kpi", m="Share of women", size=190, color=RED, font="Georgia", label=False)],
            [250, 404, 420, 70, text("of the famous dead are women.", size=20, italic=True)],
            [246, 492, 424, 196, text("Among the large professions women lead\nonly one: the companion, a label of the list\nfor people known mainly through somebody\nelse, such as Anne Boleyn. Next come\nactors, singers, nobles and activists. Of the\nexplorers only one in 25 is a woman.", size=19)],
            [690, 44, 560, 648, ch("clusteredBarChart", "Occupation", "Share of women", "Share of women in professions with 400 people or more", filter=["Occupation", jobs], also=["Part", ["A life"]], colors=["Occupation", {j: RED if j == "Companion" else INK for j in jobs}])]]),
    ]


L = lambda extra="": f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "A life"){extra})'
P = {"FamousPeople": dict(csv="people.csv", pages=pages, title="The Long Memory: 56,208 famous dead", style="broadsheet", rows="Count rows", dims="Field,Occupation,Era,Gender,Continent,Part",
    about="The dead among the famous people of Pantheon, edition 2025: 56,208 persons. Pantheon collects people who have pages in many language editions of Wikipedia; half of the persons here have 22 or more. So the list shows whom Wikipedia remembers, and Wikipedia is written mostly in rich countries and in our time. It is no measure of merit. The column Languages counts the language editions with a page. Only people whom Pantheon marks as dead are here, plus 7 persons born before 1900 whom it marks as living by mistake; 455 persons without a year of death who were born after 1900, or whose birth is not known, are left out because they could be alive. Few people born after 1950 are here, as most of them live. Early dates are rough and some persons of the old scriptures are legends; a few dates and professions in the source are plainly wrong. Each person has one profession, given by Pantheon; the five fields were joined by the author. Companion is the label of Pantheon for people known mainly as the partner or relative of somebody else. Gender comes from the source, which knows only women and men here; 10 persons have none. A century begins with the year 0, so the column 1800 holds births from 1800 to 1899. Birthplaces are known for 51,287 persons; countries are those of today and continents were found from the position. The page Cradle and grave uses 38,368 persons who died in 1800 or later with both places known, and takes the names of cities as they stand: Hollywood, Beverly Hills, Brooklyn or a district of London count on their own, only Constantinople was joined with Istanbul. The masthead is invented for this report.", source="Pantheon by Datawheel, 2025 Person Dataset, https://pantheon.world/data/datasets, retrieved on 24 December 2026, Creative Commons Attribution-ShareAlike 4.0; the prepared data of this report are under the same licence. Continents: Natural Earth 1:50m, naturalearthdata.com, public domain. Prepared: the dead selected, professions joined into five fields, periods, continents, births and deaths by city and dots of the map calculated.",
    m=[f"Lives={L()}|#,0", 'Languages=CALCULATE(MAX({T}[Languages_n]), KEEPFILTERS({T}[Part] = "A life"))|0', 'Born there=CALCULATE(SUM({T}[Born_n]), KEEPFILTERS({T}[Part] = "City"))|#,0', 'Died there=CALCULATE(SUM({T}[Died_n]), KEEPFILTERS({T}[Part] = "City"))|#,0',
       f"Share of women=DIVIDE({L(', KEEPFILTERS({T}[Gender] = ' + chr(34) + 'Woman' + chr(34) + ')')}, {L(', KEEPFILTERS({T}[Gender] <> ' + chr(34) + 'Not given' + chr(34) + ')')})|0%",
       f"Born in Europe=DIVIDE({L(', KEEPFILTERS({T}[Continent] = ' + chr(34) + 'Europe' + chr(34) + ')')}, {L(', KEEPFILTERS({T}[Continent] <> ' + chr(34) + 'Not given' + chr(34) + ')')})|0%",
       "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
