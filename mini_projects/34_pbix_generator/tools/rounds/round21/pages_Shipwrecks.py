"""Round 21: the wrecks around Ireland."""
import pandas as pd
from pages1 import ch
from pages2 import heat, wmap

PERIOD = {"1 Before 1914": "#12908E", "2 1914 to 1918": "#D6453D", "3 1919 to 1938": "#E3A008", "4 1939 to 1945": "#2F62B5", "5 U-boats sunk after the war": "#7C4DB8", "6 Since 1946": "#5C9E3A", "7 Year not known": "#A9A08F"}
GROUP = {"Sailing ships": "#12908E", "Steam and motor ships": "#E8703A", "Fishing and small boats": "#5C9E3A", "Ship, kind not clear": "#E3A008", "Submarines": "#7C4DB8", "Warships": "#D6453D"}
SEASON = ("#2F62B5", "#2F62B5", "#5C9E3A", "#5C9E3A", "#5C9E3A", "#E3A008", "#E3A008", "#E3A008", "#E8703A", "#E8703A", "#E8703A", "#2F62B5")
MONTH = dict(zip("01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(","), SEASON))
COAST = {"Cork": "#D6453D", "Dublin": "#2F62B5", "Wexford": "#12908E", "Donegal": "#7C4DB8", "Wicklow": "#5C9E3A", "Waterford": "#E3A008", "Louth": "#E8703A", "Kerry": "#D0528F", "Mayo": "#3AA0D8", "Galway": "#9B6A3C", "Clare": "#8AA624", "Sligo": "#4B5C78", "Limerick": "#B8862B"}
CAUSE = {"Ran aground": "#B8862B", "Foundered or sank": "#2F62B5", "Collision": "#7C4DB8", "Torpedo": "#D6453D", "Capsized": "#12908E", "Fire": "#E8703A", "Captured, shelled or bombed": "#D0528F", "Mine": "#4B5C78"}
PEOPLE = {"Crew saved, nobody reported lost": "#12908E", "Lives lost": "#4B5C78", "Not told": "#D8CDB6"}
CARGO = {"Coal": "#3B3B46", "Ballast (no cargo)": "#A9A08F", "Grain and flour": "#E3A008", "Iron, metal and ore": "#4B5C78", "General goods": "#3AA0D8", "Stone, slate and bricks": "#9B6A3C", "Food and animals": "#5C9E3A", "Salt": "#7FC4C9", "Timber": "#B8862B", "Wine and spirits": "#A3234E", "Sugar, tobacco and tea": "#E8703A", "Cloth and cotton": "#D0528F", "Manure and guano": "#8AA624", "Oil": "#7C4DB8"}
KIND = {"Schooner": "Sailing ships", "Steamship": "Steam and motor ships", "Brig": "Sailing ships", "Barque": "Sailing ships", "Ship": "Ship, kind not clear", "Sloop": "Sailing ships", "Smack": "Fishing and small boats", "Brigantine": "Sailing ships", "Boat": "Fishing and small boats", "Sailing Ship": "Sailing ships", "Submarine": "Submarines", "Fishing boat": "Fishing and small boats"}
WOMEN = "Mary,Elizabeth,Margaret,Eliza,Jane,Ann,Isabella,Sarah,Maria,Nancy,Mary Ann,Anne,Ellen,Fanny,Sally,Betsey,Catherine".split(",")          # names of women and men sorted by hand, for the colour only
MEN = "St. Patrick,William,James,John,George,Henry".split(",")
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "shipwrecks.csv", low_memory=False, keep_default_na=False)
    names = list(d[d.Name.ne("No name known")].Name.value_counts().index[:16])
    ncol = {n: "#D0528F" if n in WOMEN else "#2F62B5" if n in MEN else "#E3A008" for n in names}
    days = d[d.Day_lost.ne("Not known")].drop_duplicates("Day_lost").set_index("Day_lost").Month_lost
    worst = list(d[d.Day_lost.ne("Not known")].Day_lost.value_counts().index[:10])
    dec = [x for x in sorted(d.Decade.unique()) if x[:2] in ("17", "18", "19")]
    old = [x for x in dec if "1750s" <= x <= "1940s"]
    war = ["2 1914 to 1918", "4 1939 to 1945"]
    return [
        dict(key="overview", tab="Chart", kpi=["Wrecks on the list", "With a known position", "Lost in 1917", "Lost on 9 February 1861", "Lost from November to February"], prec=["Lost from November to February"], rows=[
            [1, [[1.25, wmap("Where they lie: 3,564 wrecks with a position (Ireland is the empty shape on the right)", "Cell_period", PERIOD, ranges=[[-25, -5], [46.5, 57.5]], filter=["Cell_period", list(PERIOD)])],
                 [1, [ch("columnChart", "Decade", "Wrecks", "Wrecks on the list by decade", series="Period", filter=["Decade", dec], colors=["Period", PERIOD], sort=["c", "Decade", "Ascending"], **L),
                      ch("clusteredBarChart", "Coast", "Wrecks", "Wrecks by the county or coast that the record names", filter=["Coast", list(COAST)], colors=["Coast", COAST], units=1)]]]]]),
        dict(key="storms", tab="Storms", title="Winter and storms", rows=[
            [1.15, [[1.5, heat("Decade", "Month_lost", "Wrecks", "Wrecks by decade and month", [18, 12], first=70, size=8, filter=["Month_lost", list(MONTH)], also=["Decade", old])],
                    [1, [ch("clusteredColumnChart", "Month_lost", "Wrecks", "Wrecks by month: December and January lead", filter=["Month_lost", list(MONTH)], colors=["Month_lost", MONTH], units=1, sort=["c", "Month_lost", "Ascending"]),
                         ch("clusteredBarChart", "Day_lost", "Wrecks", "The worst single days on the list", filter=["Day_lost", worst], colors=["Day_lost", {w: MONTH[days[w]] for w in worst}], units=1)]]]]]),
        dict(key="ships", tab="Ships", title="From sail to steam", rows=[
            [1, [[1, ch("hundredPercentStackedColumnChart", "Decade", "Wrecks", "Share of the kinds of ships, where the kind is known", series="Ship_group", filter=["Ship_group", list(GROUP)], also=["Decade", old], colors=["Ship_group", GROUP], sort=["c", "Decade", "Ascending"], **L)]]],
            [1.1, [[1, ch("clusteredBarChart", "Kind", "Wrecks", "The most common kinds, as the register names them", filter=["Kind", list(KIND)], colors=["Kind", {k: GROUP[g] for k, g in KIND.items()}], units=1)],
                   [1, ch("clusteredBarChart", "Name", "Wrecks", "The most common names of lost ships: Mary, 158 times", filter=["Name", names], colors=["Name", ncol], units=1)]]]]),
        dict(key="wars", tab="Wars", title="The two world wars", rows=[
            [1, [[1, wmap("Positions of wrecks from the war years, and of U-boats sunk after the war", "Cell_period", {k: PERIOD[k] for k in war + ["5 U-boats sunk after the war"]}, ranges=[[-25, -5], [46.5, 57.5]], filter=["Cell_period", war + ["5 U-boats sunk after the war"]])],
                 [1.1, [ch("columnChart", "Year_lost", "Wrecks", "Wrecks by year: 1917 is the worst year of the whole register", series="Period", filter=["Period", list(PERIOD)[1:5]], colors=["Period", PERIOD], years=[1913, 1947], **L),
                        heat("Year_lost", "Month_lost", "Wrecks", "War years by month: 100 wrecks in April 1917", [10, 12], first=60, size=8, filter=["Period", war], also=["Month_lost", list(MONTH)])]]]]]),
        dict(key="voyage", tab="Voyages", title="The last voyage: from 3,645 records with a description", rows=[
            [1, [[1, ch("clusteredBarChart", "Cause", "Wrecks", "What happened, when the text tells it", filter=["Cause", list(CAUSE)], colors=["Cause", CAUSE], units=1)],
                 [1, ch("clusteredBarChart", "Cargo", "Wrecks", "What was on board, when the text tells it: mostly coal", filter=["Cargo", list(CARGO)], colors=["Cargo", CARGO], units=1)]]],
            [0.8, [[1, ch("hundredPercentStackedBarChart", "Cause", "Wrecks", "The people on board, by what happened", series="People", filter=["Cause", list(CAUSE)], colors=["People", PEOPLE], **L)],
                   [1, ch("hundredPercentStackedColumnChart", "Decade", "Wrecks", "What happened, by decade", series="Cause", filter=["Cause", list(CAUSE)], also=["Decade", old], colors=["Cause", CAUSE], sort=["c", "Decade", "Ascending"], **L)]]]]),
    ]


N = lambda *f: "CALCULATE(COUNTROWS({T})" + "".join(f", KEEPFILTERS({x})" for x in f) + ")"
P = {"Shipwrecks": dict(csv="shipwrecks.csv", pages=pages, title="Wrecks around Ireland: 17,981 records", style="galleon", rows="Wrecks", dims="Name,Kind,Ship_group,Period,Decade,Month_lost,Coast,Cause,Cargo,People,Place,Day_lost,Year_lost",
    about="Every record in the Wreck Inventory of Ireland Database, in the version exported on 20 June 2024: 17,981 known and possible wrecks in Irish waters, in lakes and rivers and far out in the Atlantic. Many of them are graves, and the numbers here stand for people as well as ships. One record is not always one ship lost: some ships were later refloated or repaired, some records are only floating wreckage, and an unnamed wreck on the seabed may be the same ship as a named one in the archive. The register grew from newspapers, insurers and surveys, so old and small losses are missing, and a decade with more records was not always more dangerous. The year is not known for 2,190 records and the kind of ship for 7,941. Only 3,564 records have a position, mostly war losses and wrecks found by modern surveys, so the map shows one fifth of the list. A square on the map is about 6 km wide and has the colour of the period with the most wrecks in it. The periods follow the calendar years: a wreck from 1914 to 1918 was not always lost to the war. After the war the Allies sank surrendered U-boats off the north coast (Operation Deadlight). The 172 records of that group are more than the boats really sunk there, because found wrecks and named boats are listed apart. The county comes from the words in the record, also when it only says near or off. The page Voyages uses 3,645 records with a written description. Cause, cargo and the fate of the people were found by a search for key words, one answer for each record, so they are approximate. Not told means that the text says nothing about it.",
    source="Wreck Inventory of Ireland Database (Wrecks20240620_table), National Monuments Service, Department of Housing, Local Government and Heritage, Government of Ireland, https://www.arcgis.com/home/item.html?id=d4b084c880b546fabe38345461b563d2, retrieved on 23 December 2026; licence: Creative Commons Attribution 4.0 (CC BY 4.0). Prepared: kinds of ships put into groups, county taken from the place, cause, cargo and people taken from the description by key words, positions rounded to squares; names of captains and owners left out.",
    m=[f"Wrecks on the list={N()}|#,0", f"With a known position={N('NOT ISBLANK({T}[Lat])')}|#,0", f"Lost in 1917={N('{T}[Year_lost] = 1917')}|#,0", f"Lost on 9 February 1861={N('{T}[Day_lost] = ' + chr(34) + '9 February 1861' + chr(34))}|#,0",
       'Lost from November to February=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Month_lost] IN {"11 Nov", "12 Dec", "01 Jan", "02 Feb"})), CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Month_lost] <> "Not known")))|0.0%', "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
