"""Round 21: castles, palaces and fortresses of Europe in Wikidata."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank, wmap

KIND = {"Castle": "#C8324A", "Castle ruin or site": "#8A6B4F", "Chateau or Schloss": "#2F6DB5", "Fort or fortress": "#3C8D5A", "Motte or ringwork": "#2BA3A8", "Palace": "#E8A21E", "Tower house": "#7A4BB0"}
CEN = dict(zip("10th or before,11th,12th,13th,14th,15th,16th,17th,18th,19th,20th,21st".split(","), ("#54708A", "#7A4BB0", "#7A4BB0", "#2F6DB5", "#2F6DB5", "#2BA3A8", "#2BA3A8", "#3C8D5A", "#3C8D5A", "#E8A21E", "#E8A21E", "#E8A21E")))
ERA = {"1 Before 1200": "#7A4BB0", "2 1200s and 1300s": "#2F6DB5", "3 1400s and 1500s": "#2BA3A8", "4 1600s and 1700s": "#3C8D5A", "5 Since 1800": "#E8A21E"}
STATE = {"Gone": "#C8324A", "Ruin": "#8A6B4F", "Standing": "#3C8D5A"}
STYLE = {"Romanesque": "#7A4BB0", "Gothic": "#2F6DB5", "Renaissance": "#2BA3A8", "Baroque": "#3C8D5A", "Neoclassical": "#E8A21E", "Neo-Gothic": "#D770A4", "Neo-Renaissance": "#E0703A", "Eclectic": "#54708A", "Art Nouveau": "#C8324A"}
BAND = dict(zip("1 Up to 100 m,2 100 to 250 m,3 250 to 500 m,4 500 to 750 m,5 750 to 1000 m,6 Over 1000 m".split(","), ("#2F6DB5", "#2BA3A8", "#3C8D5A", "#E8A21E", "#E0703A", "#C8324A")))
L = dict(labels=False)
BOX = [[-30, 61], [34, 71.5]]


def pages(clean):
    d = pd.read_csv(clean / "castles.csv", keep_default_na=False, low_memory=False)
    top = [c for c in d.Country_group.value_counts().index if c != "Other countries"]
    dated = d[d.Era != "Not known"].Country_group.value_counts()
    old = ["Country_group", [c for c in top if dated[c] >= 150]]
    known, cen, sty = ["Era", list(ERA)], ["Century", list(CEN)], ["Style", list(STYLE)]
    alt = d[d.Altitude_m != ""].Country_group.value_counts()
    c = ["c", "Century", "Ascending"]
    return [
        dict(key="overview", tab="Map", kpi=["Places", "On the map", "Century known", "Marked as gone", "Marked as ruins"], prec=[], rows=[
            [1, [[1.75, wmap("Every square has the colour of the kind that Wikidata lists most there", "Cell_kind", KIND, BOX, filter=["Cell_kind", list(KIND)])],
                 [1, [ch("clusteredBarChart", "Kind", "Places", "Places listed, by kind", colors=["Kind", KIND], units=1), ch("clusteredColumnChart", "Era", "Places", "Built when, where the century is known", filter=known, colors=["Era", ERA], units=1, sort=["c", "Era", "Ascending"])]]]]]),
        dict(key="kinds", tab="Kinds", title="One word for each country", rows=[
            [1.25, [[1, ch("hundredPercentStackedBarChart", "Country_group", "Places", "What the listed places are: palaces in Poland and Italy, chateaux in France, sites and ruins in Germany", series="Kind", filter=["Country_group", top[:16]], colors=["Kind", KIND], **L)],
                    [1, heat("Country_group", "Kind", "Places", "Places listed: this shows how well Wikidata covers a country, not how many it has", [16, 7], filter=["Country_group", top[:16]], size=9, first=110)]]],
        ]),
        dict(key="centuries", tab="Centuries", title="When they were built", rows=[
            [1, [[1.5, ch("columnChart", "Century", "Places", "Places by century of building: castles peak in the 13th, palaces in the 19th", series="Kind", filter=cen, colors=["Kind", KIND], sort=c, **L)], [1, ch("hundredPercentStackedColumnChart", "Century", "Places", "The change from castle to palace", series="Kind", filter=["Century", list(CEN)[:-1]], colors=["Kind", KIND], sort=c, **L)]]],
            [1.35, [[1, heat("Country_group", "Century", "Share of the dated places", "Share of the dated places of the country, by century (countries with 150 dated places or more)", [len(old[1]), 12], filter=cen, also=old, size=9, first=120)]]]]),
        dict(key="ruins", tab="Ruins and styles", title="Ruins and styles", rows=[
            [1.25, [[1.2, wmap("Where Wikidata marks places as gone or in ruins", "Cell_state", {k: STATE[k] for k in ("Gone", "Ruin")}, BOX, filter=["Cell_state", ["Gone", "Ruin"]])],
                    [1, ch("clusteredBarChart", "Country_group", "Marked as gone", "Marked as gone: Germany keeps the longest list of lost castles", filter=["Country_group", [x for x in d[d.State == "Gone"].Country_group.value_counts().index if x != "Other countries"][:12]], units=1)]]],
            [1, [[1.2, ch("clusteredBarChart", "Style", "Places", "Architectural style, where it is given", filter=sty, colors=["Style", STYLE], units=1)], [1, ch("hundredPercentStackedColumnChart", "Style", "Places", "Which kind has which style", series="Kind", filter=sty, colors=["Kind", KIND], **L)]]]]),
        dict(key="records", tab="Records", title="Famous, high and little known", rows=[
            [1, [[1, rank(["Place", "Country"], ["Wiki pages"], "Wiki pages", "The most pages in Wikipedia and its sister projects")], [1, rank(["Place", "Country"], ["Altitude (m)"], "Altitude (m)", "The highest above the sea, where given (m)")],
                 [1.25, [rank(["Country_group"], ["Position", "Century given", "State given", "Style given", "Altitude given"], "Position", "What Wikidata knows: share of the places with this detail", filter=["Country_group", top[:9]]),
                         ch("clusteredColumnChart", "Altitude_band", "Places", "Altitude, for the few places where it is given", filter=["Altitude_band", list(BAND)], colors=["Altitude_band", BAND], units=1, sort=["c", "Altitude_band", "Ascending"])]]]]]),
    ]


N = lambda f: f"CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[{f}))"
P = {"Castles": dict(csv="castles.csv", pages=pages, title="Castles and palaces of Europe: 83,959 places", style="rampart", rows="Places", dims="Place,Country,Kind,Century,State,Style,Altitude_band,Country_group,Era",
    about="@", source="@",
    m=[f"On the map=COUNT({{T}}[Lon])|#,0", f"Century known={N('Era] <> ' + chr(34) + 'Not known' + chr(34))}|#,0", f"Marked as gone={N('State] = ' + chr(34) + 'Gone' + chr(34))}|#,0", f"Marked as ruins={N('State] = ' + chr(34) + 'Ruin' + chr(34))}|#,0",
       "Position=DIVIDE(COUNT({T}[Lon]), COUNTROWS({T}))|0%", "Altitude given=DIVIDE(COUNT({T}[Altitude_m]), COUNTROWS({T}))|0%", *(f'{n}=DIVIDE({N(f"{c}] <> {chr(34)}{v}{chr(34)}")}, COUNTROWS({{T}}))|0%' for n, c, v in (("Century given", "Era", "Not known"), ("State given", "State", "Not recorded"), ("Style given", "Style", "Not recorded"))),
       "Share of the dated places=DIVIDE(COUNTROWS({T}), CALCULATE(COUNTROWS({T}), REMOVEFILTERS({T}[Century]), {T}[Era] <> \"Not known\"))|0%",
       "Wiki pages=MAX({T}[Wiki_pages])|#,0", "Altitude (m)=MAX({T}[Altitude_m])|#,0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
P["Castles"]["about"] = ("Castles, castle ruins, chateaux, palaces, forts and tower houses of Europe that have an entry in Wikidata, the free database that volunteers fill: 83,959 places in 46 countries. The numbers show how well Wikidata covers a country, not how many castles it has. Countries where somebody loaded a whole register look rich, others look empty, so please do not read the counts as a ranking. "
    "Words differ too: an Italian palazzo and a Polish palac are often a town house or a manor, a French chateau can be a castle or a country house, and the lists of heritage offices use their own words. A place with several kinds is counted once, in this order: ruin or site, motte or ringwork, tower house, fort, castle, palace, chateau. A place with two countries is counted in the first one. "
    "Details are often missing: 83% of the places have a position, 17% a century of building, 13% a state, 9% a style and 3% an altitude. In France only 60% have a position, so the map shows too few there. The century is that of the first date given, which can be an older building on the same spot; ten dates that were clearly centuries typed as years were left out. Gone and ruin are the words of Wikidata or of the kind of the place; a place without a state can be a ruin as well. Most of the places marked as gone are in Germany, because lost castles there have entries of their own; it does not mean that Germany lost more castles than others. "
    "On the maps a dot is a square of about 0.5 degrees. Of Russia only the part west of 60 degrees east is here, of Turkey only the part around Istanbul and Thrace; Cyprus, Georgia, Armenia and Azerbaijan are not included. Wiki pages counts the pages about the place in Wikipedia in all languages and its sister projects.")
P["Castles"]["source"] = ("Wikidata, query service https://query.wikidata.org, retrieved on 23 December 2026. Licence: Creative Commons CC0 1.0, all structured data is in the public domain, https://www.wikidata.org/wiki/Wikidata:Licensing. "
    "Prepared: all entries of the classes castle, palace, fort and chateau with 160 classes under them, joined into seven kinds; names of styles and states joined into groups.")
