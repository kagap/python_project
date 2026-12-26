"""Round 23: the places of the ancient world."""
import pandas as pd
from pages1 import ch
from pages2 import heat

INK, TERRA, DEEP, OCHRE = "#2A2522", "#B0432A", "#255C73", "#D29A3A"
ERA = {"1 Before 330 BC": INK, "2 From 330 to 30 BC": OCHRE, "3 From 30 BC to AD 300": TERRA, "4 After AD 300": "#1E6F93"}
STONE = ["Settlements", "Villas and farms", "Forts and camps", "Temples and sanctuaries", "Theatres", "Amphitheatres", "Baths", "Aqueducts and dams", "Mines and quarries"]
ORDER = {"Amphitheatres": "Arenas", "Villas and farms": "Villas", "Forts and camps": "Forts", "Temples and sanctuaries": "Temples", "Aqueducts and dams": "Aqueducts", "Mines and quarries": "Mines"}


def pages(clean):
    d = pd.read_csv(clean / "ancient.csv", low_memory=False, keep_default_na=False)
    k = d[d.Part == "Kind"].assign(n=lambda x: x.Places_n.astype(int))
    kinds = list(k.groupby("Kind").n.sum().nlargest(19).index)
    lands = list(k[~k.Country.isin(["Place lost", "At sea"]) & k.Kind.isin(STONE)].groupby("Country").n.sum().nlargest(14).index)
    lost = k.assign(l=k.Lost_n.astype(int)).groupby("Kind")[["n", "l"]].sum()
    top = list((lost.l / lost.n).nlargest(9).index)
    bar = {x: TERRA if x in ("Settlements", "Amphitheatres") else DEEP for x in kinds}
    text = lambda t, **q: dict(kind="text", text=t, **q)
    return [
        dict(key="map", tab="The map", free=[
            [30, 30, 1116, 660, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Era", title="", ranges=[[-25, 62], [20, 60]], colors=ERA, filter=["Part", ["Stone"]], axes=False, legend=False)],
            [58, 566, 146, 52, dict(kind="kpi", m="Places", size=44, color=TERRA, font="Georgia", label=False)],
            [206, 562, 256, 64, text("places. Each stone is a square of the\nmap, in the colour of the age in which\nmost of its places begin.", size=13)]]),
        dict(key="kinds", tab="Kinds", free=[
            [376, 160, 760, 480, ch("clusteredBarChart", "Kind", "Places of the kind", "", colors=["Kind", bar], filter=["Kind", kinds], units=1)],
            [384, 646, 740, 40, text("A place can be of more than one kind. Settlements run from hamlets to Rome.", size=15, italic=True)]]),
        dict(key="ages", tab="Ages", free=[
            [40, 250, 1096, 400, ch("areaChart", "Year_no", "Places in use", "", filter=["Part", ["Year"]], colors=None, years=[-1000, 700], labels=False, axes=False, sort=["c", "Year_no", "Ascending"])],
            [56, 150, 250, 90, dict(kind="kpi", m="In use around AD 110", size=74, color=TERRA, font="Georgia", label=False)],
            [312, 152, 420, 90, text("places in use around AD 110. Around 65 BC\nit was less than half as many. The steps come\nfrom the historians, who date by period.", size=17)]]),
        dict(key="lands", tab="Lands", free=[
            [370, 40, 774, 640, heat("Country", "Kind_short", "Share of all places of the kind", "Share of all places of one kind that stand in the country of today", [14, 9], filter=["Country", lands], also=["Kind_short", [ORDER.get(s, s) for s in STONE]], size=13, first=150)],
            [44, 550, 312, 130, text("Italy keeps two of five amphitheatres.\nBritain leads in forts, Greece in\ntemples, and France has nearly as\nmany villas as Italy.", size=17)]]),
        dict(key="lost", tab="Lost", free=[
            [90, 220, 480, 150, dict(kind="kpi", m="Lost places", size=130, color="#FFFFFF", font="Georgia", label=False, align="center")],
            [130, 372, 400, 84, text("places have a name\nbut no position on the map", size=22, bold=True, ink="#FFFFFF", align="center")],
            [664, 150, 476, 410, ch("clusteredBarChart", "Kind", "Share lost", "Share of places without a position, by kind", filter=["Kind", top], colors=["Kind", {x: TERRA if x in ("Peoples", "Islands") else DEEP for x in top}])],
            [676, 576, 460, 104, text("More than one island in four is lost: an old text\ngives its name, but not where it lay. Buildings\nare rarely lost: they are in the list because\nsomebody found them.", size=17)]]),
    ]


Q = lambda part, extra="": f'KEEPFILTERS({{T}}[Part] = "{part}"){extra}'
KIND = 'CALCULATE(SUM({T}[Places_n]), ' + Q("Kind") + ")"
P = {"AncientPlaces": dict(csv="ancient.csv", pages=pages, title="The ancient world in 42,573 places", style="mosaic_floor", rows="Count rows", dims="Kind,Country,Era,Known,Part",
    about="Every place in Pleiades, an open gazetteer of the ancient world kept by historians: 42,573 entries on 24 December 2026. A place can be a town, a villa, a river, a people or a single building, so the entries are not equal in size. The list grew out of an atlas of the Greek and Roman world, so the lands around the Mediterranean are dense and India, Arabia and Africa south of the Sahara are thin: an empty part of the map means that few places are in the list, not that nobody lived there. The ages: an entry has an earliest and a latest year, mostly the borders of a period (750, 550, 330 and 30 BC, AD 300 and 640). The page Ages counts the places whose earliest and latest year enclose the year, also when there is a gap between them; 2,787 places have no date and are left out there. A place that begins in 30 BC may in truth be a little older or younger. The map shows 30,165 dated places that begin before AD 640 between 11 degrees west and 62 degrees east; a few places in the Sahara under the title plate are left out. A stone takes the age that is most common among its places. Kinds: 65 types of Pleiades were joined into 20 kinds; a place with several types counts in each kind, and 9,717 places have no kind here, most of them because their type is not known. Lost places are the 7,606 entries without any position. Countries are the countries of today on the map of Natural Earth and say nothing about ancient borders; a place in the sea takes the nearest land within half a degree.",
    source="Pleiades, a gazetteer of past places, Ancient World Mapping Center and Institute for the Study of the Ancient World, https://pleiades.stoa.org/downloads, daily export of 24 December 2026, retrieved on 24 December 2026, Creative Commons Attribution 3.0. Countries and coast: Natural Earth 1:50m, naturalearthdata.com, public domain. Prepared: 65 types joined into 20 kinds, the country of today found from the position, map squares and places in use by year counted.",
    m=[f"Places=CALCULATE(COUNTROWS({{T}}), {Q('A place')})|#,0", f"Lost places=CALCULATE(COUNTROWS({{T}}), {Q('A place')}, KEEPFILTERS({{T}}[Known] = \"Place lost\"))|#,0", f"Places of the kind={KIND}|#,0",
       f"Share of all places of the kind=DIVIDE({KIND}, CALCULATE(SUM({{T}}[Places_n]), {Q('Kind')}, REMOVEFILTERS({{T}}[Country])))|0%", f"Share lost=DIVIDE(CALCULATE(SUM({{T}}[Lost_n]), {Q('Kind')}), {KIND})|0%",
       f"Places in use=CALCULATE(SUM({{T}}[Places_n]), {Q('Year')})|#,0", f"In use around AD 110=CALCULATE(SUM({{T}}[Places_n]), {Q('Year')}, KEEPFILTERS({{T}}[Year_no] = 110))|#,0", "Longitude=AVERAGE({T}[Cell_lon])|0.0", "Latitude=AVERAGE({T}[Cell_lat])|0.0"])}
