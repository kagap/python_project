"""Round 23: the cattle of Switzerland, a paper cut."""
import pandas as pd
from pages1 import ch
from pages2 import wmap

INK, WHITE, RED = "#141414", "#FFFFFF", "#C8102E"
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
TOP = "Bella,Fiona,Bianca,Sina,Tina,Nora,Luna,Nina,Belinda,Diana".split(",")
LINES = {"Holstein": INK, "Braunvieh": RED, "Original Braunvieh": "#E8909C", "Limousin": "#8C8C8C"}
RARE = ["Highland Cattle", "Wagyu", "Water buffalo", "Yak", "Bison"]
txt = lambda t, size=14, **k: dict(kind="text", text=t, size=size, **k)


def tongue(lang, colour, names, **k):
    return ch("clusteredBarChart", "Name", "Cows with the name", "", filter=["Language", [lang]], colors=["Name", {n: colour for n in names}], units=1, **k)


def pages(clean):
    d = pd.read_csv(clean / "SwissCows.csv", keep_default_na=False, low_memory=False)
    by = lambda q: list(d[d.Language.eq(q)].Name)
    return [
        dict(key="names", tab="Bella", title="Bella", free=[
            [540, 216, 200, 56, dict(kind="kpi", m="Cows called Bella", size=32, color=WHITE, label=False, align="center")],
            [540, 270, 200, 62, txt("of them live in\nSwitzerland", 13, ink=WHITE, align="center")],
            [220, 446, 840, 144, ch("clusteredColumnChart", "Name", "Cows with the name", "The ten most common names of cows and heifers, 28 February 2025", filter=["Part", ["Top names"]], colors=["Name", {n: RED if n == "Bella" else INK for n in TOP}], units=1, sort=["m", "Cows with the name", "Descending"], title_size=11)]]),
        dict(key="tongues", tab="Languages", title="Languages", free=[
            [476, 134, 328, 420, tongue("French", RED, by("French"))],
            [180, 220, 238, 306, tongue("German", INK, by("German"))],
            [862, 220, 238, 306, tongue("Italian", INK, by("Italian"))]]),
        dict(key="breeds", tab="Breeds", free=[
            [170, 100, 640, 420, ch("lineChart", "Year_no", "Cattle of the breed", "Animals of the breed at the end of September", series="Breed", filter=["Breed", list(LINES)], colors=["Breed", LINES], years=[2010, 2026], labels=False, title_size=12)],
            [830, 100, 285, 220, ch("clusteredBarChart", "Breed", "Cattle in September 2026", "The unusual ones, 2026", filter=["Breed", RARE], colors=["Breed", {b: RED if b == "Wagyu" else INK for b in RARE}], units=1, title_size=12)],
            [834, 330, 275, 180, txt("Holstein passed Braunvieh in April 2024. Part of the fall is a change of label: Original Braunvieh grew from 388 to 54,798. Both brown breeds together lost 37 of 100 animals.", 14)]]),
        dict(key="cantons", tab="Cantons", free=[
            [260, 162, 760, 344, wmap("", "Density", {"under 15": "#CFCFCF", "15 to 39": "#EBA3AD", "40 to 69": RED, "70 or more": INK}, ranges=[[5.8, 10.6], [45.75, 47.9]], filter=["Part", ["Map"]], axes=False, legend=False)],
            [330, 506, 620, 64, txt("Cattle on a square kilometre of the canton, 2025. Ticino has 4.\n42 of 100 Swiss cows live in the mountain zones.", 13, align="center")]]),
        dict(key="calves", tab="Calves", free=[
            [180, 122, 920, 390, ch("clusteredColumnChart", "Month_name", "Calves in an average month", "Calves born in an average month, 2010 to 2025", filter=["Month_name", MON], colors=["Month_name", {m: INK if m == "10 Oct" else WHITE for m in MON}], units=1, sort=["c", "Month_name", "Ascending"], ink=WHITE, title_size=13)]]),
    ]


Q = lambda col, part, *c: f'CALCULATE(SUM({{T}}[{col}]), KEEPFILTERS({{T}}[Part] = "{part}")' + "".join(f", KEEPFILTERS({x})" for x in c) + ")"
P = {"SwissCows": dict(csv="SwissCows.csv", pages=pages, title="Bella and her sisters: the cattle of Switzerland", style="paper_cut", rows="Rows in the table", dims="Name,Language,Breed,Canton,Kind,Zone,Month_name,Year_no,Part",
    about="The cattle of Switzerland: names, breeds, births and where they live. Every animal has an ear tag and an entry in the national animal movement database, so births and breeds are full counts. Names: the ten most common names of living cows and heifers on 28 February 2025, in the whole country and by the language of the owner. The source gives only these lists; it says that most names appear only once. The list was taken offline later, so the last public copy in the Internet Archive was used. Two names of the Italian top ten have the same number and share a place. Breeds: animals registered at the end of September of each year, 2010 to 2026. Water buffalo, yak and bison are in the same register. The label Red and white cattle (506,405 animals in 2010, 9,716 in 2026) was replaced over the years by Red Holstein, Swiss Fleckvieh and others, so these breeds cannot be compared over time and are left out of the chart. Original Braunvieh was hardly used as a label of its own in 2010, so part of the fall of Braunvieh is a change of label. Calves: births reported to the database, the average of 16 years for each month. Cantons: the count of farm animals in 2025, 1,528,177 cattle. Cattle on a square kilometre divide by the whole area of the canton with lakes and rock, measured on the map for this report, so they are approximate. Mountain zones are the zones I to IV of Swiss farm policy.",
    source="Names: Cattle, Names of the females, Identitas AG, state of 28 February 2025, copy of 13 March 2025 at web.archive.org of tierstatistik.identitas.ch/data/cattle-topNamesFemale.csv. Breeds and births: Identitas AG, https://www.identitas.ch/tierstatistik, state of 19 October 2026. Cantons and zones: Federal Statistical Office, farm structure survey, table px-x-0702000000_108, https://www.pxweb.bfs.admin.ch. All are listed on opendata.swiss as open use, must provide the source. Shapes of the cantons: Natural Earth 1:10m, naturalearthdata.com, public domain. Retrieved on 24 December 2026. Prepared: tables put into one, names of breeds, cantons and zones translated, dots of the map and areas worked out.",
    m=[f"Cows with the name={Q('Cows', 'Top names').replace(' = ' + chr(34) + 'Top names' + chr(34), ' IN {' + chr(34) + 'Top names' + chr(34) + ', ' + chr(34) + 'Names by language' + chr(34) + '}')}|#,0", "Cows called Bella=" + Q("Cows", "Top names", '{T}[Name] = "Bella"') + "|#,0",
       f"Cattle of the breed={Q('Cattle', 'Breeds')}|#,0", f"Cattle in September 2026={Q('Cattle', 'Breeds', '{T}[Year_no] = 2026')}|#,0",
       "Calves in an average month=DIVIDE(" + Q("Calves", "Births") + ", 16)|#,0", f"Cattle in the canton={Q('Cattle', 'Cantons')}|#,0", f"Cattle on a square kilometre=DIVIDE({Q('Cattle', 'Cantons')}, {Q('Km2', 'Cantons')})|0", "Longitude=AVERAGE({T}[Dot_lon])|0.00", "Latitude=AVERAGE({T}[Dot_lat])|0.00"])}
