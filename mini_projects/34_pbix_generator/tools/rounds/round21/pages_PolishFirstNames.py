"""Round 21: first names of children in Poland."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SEX = {"Girls": "#E8577E", "Boys": "#2B8FC9"}
END = {"Other ending": "#8E5BD0"}
PAL = ["#E8577E", "#F28C38", "#F5BF2E", "#8CC152", "#2FA88F", "#2B8FC9", "#5563C1", "#8E5BD0", "#D85FC0", "#A9714B", "#5FC6D8", "#40305E"]
UP = {"Zofia": "#E8577E", "Hanna": "#F28C38", "Pola": "#D85FC0", "Leon": "#2B8FC9", "Ignacy": "#2FA88F", "Nikodem": "#5563C1"}
JUMP = {"Klaudiusz": "#5563C1", "Amelia": "#E8577E", "Karol": "#2FA88F"}
L = dict(labels=False)
Y = [1999, 2026]


def pages(clean):
    d = pd.read_csv(clean / "firstnames.csv", keep_default_na=False, dtype=str)
    p = d[d.Part.eq("Poland")]
    best = lambda s: sorted(p[p.Sex.eq(s) & p.Best_rank.isin(["1", "2", "3"])].Best_year_and_name.unique())
    top = lambda s, y: list(p[p.Sex.eq(s) & p.Year_no.eq(y) & p.Order_no.astype(int).le(10)].First_name)
    letters = lambda s: dict(zip(sorted(x for x in p[p.Sex.eq(s)].First_letter.unique() if x != "other"), PAL)) | {"other": "#C9C2D3"}
    girls, boys = ["Sex", ["Girls"]], ["Sex", ["Boys"]]
    bar = lambda s, y, t: dict(ch("clusteredBarChart", "First_name", f"{s} born in {y}", t, filter=["First_name", top(s, str(y))], colors=["First_name", dict.fromkeys(top(s, str(y)), SEX[s])], units=1), also=["Sex", [s]])
    r = d[d.Part.eq("Region")].astype({"Children_n": int})
    fav = [n for s in SEX for n in r[r.Sex.eq(s)].groupby("First_name").Children_n.sum().nlargest(5).index]
    h = lambda s: dict(heat("Best_year_and_name", "Year_no", "Per 1,000 children", f"{s}: every name that reached the top three. Out of 1,000 {s.lower()}, how many got it (first the year when its share was highest)", [len(best(s)), 26], first=130, size=10, filter=["Best_year_and_name", best(s)]), also=["Sex", [s]])
    return [
        dict(key="overview", tab="Nursery", kpi=["Children counted", "Different names", "Children in 2000", "Children in 2025", "Top ten share, girls 2025"], prec=["Top ten share, girls 2025"], rows=[[1.05, [[1, h("Girls")]]], [1, [[1, h("Boys")]]]]),
        dict(key="topten", tab="Top ten", title="The ten most popular names", rows=[
            [1.15, [[1, bar("Girls", 2000, "Girls born in 2000")], [1, bar("Girls", 2025, "Girls born in 2025")], [1, bar("Boys", 2000, "Boys born in 2000")], [1, bar("Boys", 2025, "Boys born in 2025")]]],
            [1, [[1.3, ch("lineChart", "Year_no", "Share of the top ten names", "The top ten names cover fewer girls than before; for boys the fall stopped in 2014", series="Sex", filter=["Part", ["Poland"]], colors=["Sex", SEX], years=Y, **L)],
                 [1, ch("columnChart", "Year_no", "Children", "Children in the lists by year of birth", series="Sex", filter=["Part", ["Poland"]], colors=["Sex", SEX], years=Y, **L)]]]]),
        dict(key="fashion", tab="Fashion", title="Names that rose and fell", rows=[
            [1, [[1.35, dict(kind="bubble", cat="Dot_name", m=["Per 1,000 in 2000 to 2002", "Per 1,000 in 2023 to 2025"], series="Sex", title="Low and right: names that went out. High and left: names that came in", filter=["Part", ["Change"]], ranges=[[0, 95], [0, 50]])],
                 [1, [ch("lineChart", "Year_no", "Children", "From under 1,000 children in 2000 to the favourites of today", series="First_name", filter=["First_name", list(UP)], also=["Part", ["Poland"]], colors=["First_name", UP], years=Y, **L),
                      ch("lineChart", "Year_no", "Children", "Sudden jumps: Klaudiusz in 2001, Amelia in 2002, Karol in 2005", series="First_name", filter=["First_name", list(JUMP)], also=["Part", ["Poland"]], colors=["First_name", JUMP], years=Y, **L)]]]]]),
        dict(key="letters", tab="Letters", title="First letters and length", rows=[
            [1.15, [[1, dict(ch("hundredPercentStackedColumnChart", "Year_no", "Children", "Girls by the first letter: K, N and W give way to L, Z and H", series="First_letter", filter=girls, colors=["First_letter", letters("Girls")], years=Y, **L), also=["Part", ["Poland"]])],
                    [1, dict(ch("hundredPercentStackedColumnChart", "Year_no", "Children", "Boys by the first letter: K, D and P give way to A, F, L and N", series="First_letter", filter=boys, colors=["First_letter", letters("Boys")], years=Y, **L), also=["Part", ["Poland"]])]]],
            [1, [[1, ch("lineChart", "Year_no", "Average letters in a name", "Names of girls lost a letter: since 2011 they are shorter than names of boys", series="Sex", filter=["Part", ["Poland"]], colors=["Sex", SEX], years=Y, **L)],
                 [1, ch("clusteredColumnChart", "Year_no", "Girls whose name does not end in a", "Girls whose name does not end in a, such as Nel or Noemi", series="Ending", filter=["Ending", ["Other ending"]], colors=["Ending", END], years=Y, **L)]]]]),
        dict(key="regions", tab="Regions", title="The sixteen voivodeships, 2023 to 2025", rows=[
            [1, [[1, [dict(kind="bubble", cat="Region", m=["Longitude", "Latitude", "Children in the region"], series="Favourite_boy", title="The first name for boys: Nikodem, but Jan in Mazowieckie and Leon in two regions", filter=["Part", ["Region"]], ranges=[[13.6, 24.6], [49.2, 54.9]]),
                      rank(["First_name", "Region"], ["Children with the name", "Times the Polish average"], "Times the Polish average", "Local favourites: 60 children or more", filter=["Local", ["Local"]])]],
                 [1.15, dict(heat("Region", "First_name", "Per 1,000 in the region", "Out of 1,000 girls or 1,000 boys of the region, how many got the name", [16, 10], first=145, size=9, filter=["First_name", fav]), also=["Part", ["Region"]])]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


F = lambda c, v: f', KEEPFILTERS({{T}}[{c}] = {v})'
Q = lambda x: f'"{x}"'
N = lambda sex, y: s("Children_n", "Poland", F("Sex", Q(sex)) + F("Year_no", y))
one = lambda c: f"AVERAGE({{T}}[{c}])"
P = {"PolishFirstNames": dict(csv="firstnames.csv", pages=pages, title="From Natalia to Nikodem: first names in Poland", style="cradle", rows="Name rows", dims="Period,Sex,Year_no,First_name,First_letter,Ending,Place_in_list,Region,Favourite_boy,Favourite_girl,Best_year_and_name,Part",
    about="@ABOUT@",
    source="Imiona nadawane dzieciom w Polsce (first names given to children in Poland), Ministry of Digital Affairs, PESEL register, dane.gov.pl, https://dane.gov.pl/pl/dataset/219, retrieved on 23 December 2026, licence CC0 1.0. Prepared: 19 files joined (13 for Poland, 6 for the regions), capital letters turned into normal writing, shares, ranks, letters and lengths calculated.",
    m=[f"Children counted={s('Children_n', 'Poland')}|#,0", 'Different names=CALCULATE(DISTINCTCOUNT({T}[First_name]), KEEPFILTERS({T}[Part] = "Poland"))|#,0', f"Children in 2000={s('Children_n', 'Poland', F('Year_no', 2000))}|#,0", f"Children in 2025={s('Children_n', 'Poland', F('Year_no', 2025))}|#,0",
       f"Top ten share, girls 2025=DIVIDE({s('Children_n', 'Poland', F('Sex', Q('Girls')) + F('Year_no', 2025) + F('Place_in_list', Q('Top ten')))}, {N('Girls', 2025)})|0.0%",
       f"Children={s('Children_n', 'Poland')}|#,0", f"Per 1,000 children=DIVIDE({s('Per_1000', 'Poland')}, CALCULATE(DISTINCTCOUNT({{T}}[Year_no]), KEEPFILTERS({{T}}[Part] = \"Poland\")))|0",
       *(f"{a} born in {b}={N(a, b)}|#,0" for a in SEX for b in (2000, 2025)), f"Share of the top ten names=DIVIDE({s('Children_n', 'Poland', F('Place_in_list', Q('Top ten')))}, {s('Children_n', 'Poland')})|0.0%",
       f"Average letters in a name=DIVIDE({s('Letters_n', 'Poland')}, {s('Children_n', 'Poland')})|0.00", f"Girls whose name does not end in a=DIVIDE({s('Children_n', 'Poland', F('Sex', Q('Girls')) + F('Ending', Q('Other ending')))}, {s('Children_n', 'Poland', F('Sex', Q('Girls')) + ', REMOVEFILTERS({T}[Ending])')})|0.0%",
       f"Per 1,000 in 2000 to 2002={one('Early')}|0.0", f"Per 1,000 in 2023 to 2025={one('Late')}|0.0", f"Children in the region={s('Children_n', 'Region')}|#,0", f"Children with the name={s('Children_n', 'Region')}|#,0", f"Per 1,000 in the region={s('Per_1000', 'Region')}|0",
       f"Times the Polish average={one('Times_n')}|0.0", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
P["PolishFirstNames"]["about"] = ("First names of children born in Poland from 2000 to 2025, as written in the PESEL register: only the first of the given names, one count for each child. "
    "Rare names are missing: up to 2012 the lists leave out names given to fewer than five children in a year, from 2013 those given to one child. So the number of children is a little lower than the number of births, and the jump in the number of different names in 2013 is only a change of the rule. "
    "A spelling is a name of its own: Kuba and Jakub, Nikola and Nicola, Sofiia and Zofia are counted apart. Shares per 1,000 divide by all girls or all boys in the list of the year. "
    "In the first heat maps the year before a name is the year between 2000 and 2025 when its share was highest. The lists say nothing about why parents choose a name. The jump of Karol in 2005 falls in the year when Pope John Paul II, born Karol Wojtyła, died. "
    "The regions are those where the birth was registered, for 2023 to 2025 together; names given to one child in a region are missing there, and children without a region (1,124 in 2024 and 2025) are left out. Local favourites are names with at least 60 children in the region and at least 2.15 times the average share. "
    "The dots of the voivodeships were placed by hand and are approximate.")
