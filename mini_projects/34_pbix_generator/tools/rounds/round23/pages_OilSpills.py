"""Round 23: oil spills and other incidents at sea."""
import pandas as pd
from pages1 import ch

WHITE = "#FFFFFF"
CELL = {"1 Smaller or unknown": WHITE, "2 100,000 gallons or more": "#2FD3CF", "3 10 million or more": "#FF62C8"}
MAT = {"Diesel": WHITE, "Crude oil": "#2FD3CF", "Heavy fuel oil": "#9B7BFF", "Gasoline and jet fuel": "#FF62C8", "Other or unnamed oil": "#F4C430", "Chemicals and other things": "#80858F"}


def text(t, size=14, **k):
    return dict(kind="text", text=t, size=size, **k)


def pages(clean):
    d = pd.read_csv(clean / "OilSpills.csv", keep_default_na=False)
    states = list(d[~d.State.str.startswith("Not clear")].State.value_counts().index[:7])
    bands = sorted(b for b in d.Size_band.unique() if not b.startswith("9"))
    big = [b for b in d.Biggest.unique() if b != "No"]
    on = dict(ink=WHITE, muted="#C9CCD3")
    return [
        dict(key="map", tab="Map", title="Map", free=[
            [425, 50, 805, 540, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Cell_band", colors=CELL, ranges=[[-181, -60], [15, 72]], filter=["In_frame", ["Yes"]], title="", axes=False, **on)],
            [26, 200, 310, 60, text("answered by the scientists of NOAA\nsince the 1980s, with a few older cases", 11, ink="#55565E")],
            [20, 285, 315, 290, ch("clusteredBarChart", "State", "Incidents", "Louisiana calls most", filter=["State", states], colors=["State", {s: "#C8329F" if s == "Louisiana" else "#0B0B0E" for s in states}], units=1)]]),
        dict(key="size", tab="Size", title="Size", free=[
            [40, 118, 740, 335, ch("clusteredColumnChart", "Size_band", "Incidents", "Incidents by the gallons that could have been spilled", filter=["Size_band", bands], colors=["Size_band", {b: "#FF62C8" if b[0] == "8" else "#2FD3CF" if b[0] in "67" else WHITE for b in bands}], sort=["c", "Size_band", "Ascending"], units=1, **on)],
            [820, 26, 425, 430, ch("clusteredBarChart", "Biggest", "Million gallons at risk", "The ten largest amounts of oil at risk, million gallons", filter=["Biggest", big], colors=["Biggest", {b: "#FF62C8" for b in big}], units=1, **on)],
            [640, 658, 500, 56, text("gallons: half of the 2,585 incidents with a known amount\nare smaller. It is what could have been spilled, not what was.", 11)]]),
        dict(key="fuel", tab="Fuel", title="Fuel", free=[
            [150, 262, 1010, 285, ch("hundredPercentStackedColumnChart", "Year_no", "Incidents", "Share of the incidents of each year by material, where it is known", series="Material", filter=["Material", list(MAT)], colors=["Material", MAT], years=[1984, 2027], labels=False, **on)],
            [580, 88, 640, 70, text("Of the incidents with a known material, 36% are about diesel, the fuel of fishing\nboats and tugs. Crude oil makes 16%. Many small cases beat a few famous tankers.", 12)],
            [840, 640, 400, 60, text("Year by year since 1984. White is diesel.", 11, ink="#55565E")]]),
        dict(key="whales", tab="Whales", title="Whales", free=[
            [290, 280, 650, 250, ch("clusteredColumnChart", "Year_no", "Whale calls", "Calls about whales by year", filter=["Whale", ["Whale"]], colors=["Whale", {"Whale": "#2FD3CF"}], years=[2006, 2027], units=1, **on)],
            [500, 32, 400, 110, text("Many ask where a dead whale will drift.\n18 were gray whales, 9 right whales\nand 7 humpbacks.", 13)],
            [840, 610, 410, 90, text("Also in the log: molasses in the harbour of Honolulu (2013),\nfish eggs in Louisiana (1992) and the eruption of\nthe volcano Redoubt in Alaska (2009).", 11, ink="#55565E")]]),
    ]


P = {"OilSpills": dict(csv="OilSpills.csv", pages=pages, title="Black water: oil spills and other trouble at sea", style="ink_blot", rows="Incidents", dims="State,Material,Threat,Size_band,Year_no,Whale,Species,Biggest,Cell_band,In_frame",
    about="4,953 incidents from the public log of the Office of Response and Restoration of NOAA, from March 1967 (one case is older, 1957) to November 2026. The log holds selected oil spills off the coasts of the United States and other cases where the office gave scientific support, so it is not a full count of all spills. Cases before 1985 are few, come from other databases and are mostly famous ones; years before 1985 cannot be compared with later ones. More calls in a year can mean more reports and not more spills. The amount is the largest possible release in gallons as noted by NOAA: it can be the whole cargo of a ship that lost nothing or little. It is known and above zero for 2,585 incidents. One US gallon is 3.8 litres. The material is a free text in the source; it was sorted by key words into six groups, where a text with crude oil counts as crude oil and a text with diesel and another oil counts as diesel. It is missing or unclear for 1,177 incidents. The state was read from the name and the place of the incident and is not clear for 712 of them, for example far from the coast. Whale calls are incidents with a whale in the name or the material, without places and ships of that name. Positions are approximate; a dot on the map is a square of 0.4 by 0.3 degrees, coloured by its largest amount, and 145 incidents outside the frame are not drawn. Street addresses were removed from the names.",
    source="IncidentNews, Raw Incident Data, NOAA Office of Response and Restoration, https://incidentnews.noaa.gov/raw/index, retrieved on 24 December 2026. The page says: the contents are in the public domain; there is no copyright restriction. Prepared: groups of materials, size bands, states and whale calls derived from the texts, positions rounded, descriptions left out.",
    m=["Whale calls=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Whale] = \"Whale\"))|0", "Million gallons at risk=DIVIDE(MAX({T}[Gallons]), 1000000)|#,0", "Half are smaller than (gallons)=CALCULATE(MEDIAN({T}[Gallons]), KEEPFILTERS({T}[Gallons] > 0))|#,0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
