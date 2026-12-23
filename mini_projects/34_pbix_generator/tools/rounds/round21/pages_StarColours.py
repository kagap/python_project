"""Round 21: the colours of the stars."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

C = {"1 O violet-blue": "#A56BFF", "2 B blue": "#4F9BFF", "3 A blue-white": "#8FE6FF", "4 F white": "#F7F3D0", "5 G yellow": "#FFE04A", "6 K orange": "#FF9A3C", "7 M red": "#FF4F5E", "8 Another or none": "#5FE08A"}
SZ = {"1 Supergiant": "#FF4F5E", "2 Bright giant": "#FF9A3C", "3 Giant": "#FFE04A", "4 Subgiant": "#5FE08A", "5 Dwarf": "#4F9BFF"}
DIST = ["1 Under 50", "2 50 to 100", "3 100 to 200", "4 200 to 400", "5 400 to 800", "6 800 to 1,600", "7 Over 1,600"]
LEFT = dict(zip(["1 Before year 0", "2 Years 0 to 500", "3 500 to 1000", "4 1000 to 1500", "5 1500 to 1800", "6 1800 to 1900", "7 1900 to 1950", "8 Since 1950"], ["#A56BFF", "#4F9BFF", "#3FD9E8", "#5FE08A", "#FFE04A", "#FF9A3C", "#FF5C6C", "#FF86C8"]))
MILKY = dict(zip(["1 Under 10 degrees", "2 10 to 20", "3 20 to 30", "4 30 to 45", "5 45 to 60", "6 Over 60 degrees"], ["#2F7BFF", "#4F9BFF", "#6FB6FF", "#8FCBFF", "#B0DDFF", "#D0ECFF"]))
SEVEN = list(C)[:7]
L = dict(labels=False)
UP = lambda c: ["c", c, "Ascending"]


def pages(clean):
    d = pd.read_csv(clean / "stars.csv", keep_default_na=False, low_memory=False)
    g = d[d.Constellation.ne("Not given")].groupby("Constellation").Colour_class.agg(n="size", blue=lambda s: s.str[0].isin(["1", "2"]).mean(), red=lambda s: s.str[0].isin(["6", "7"]).mean())
    g = g[g.n >= 40]
    big = list(g.n.nlargest(16).index)
    blue, red = list(g.blue.nlargest(12).index), list(g.red.nlargest(12).index)
    return [
        dict(key="overview", tab="Sky", kpi=["Stars", "Constellations", "Share brighter than the Sun", "Median distance (light-years)", "Red dwarfs"], prec=["Share brighter than the Sun"], rows=[
            [1, [[2.2, dict(kind="map", cell="Star", m=["Along the Milky Way", "Above or below it"], series="Colour_class", title="The whole sky as an oval, the Milky Way along the middle: the blue stars keep close to it (stars down to magnitude 5.4)", ranges=[[-103, 103], [-52, 52]], colors=C, filter=["Naked_eye_map", ["On the map"]])],
                 [1, [ch("clusteredBarChart", "Colour_class", "Stars", "Stars by colour: orange leads", colors=["Colour_class", C], units=1, sort=UP("Colour_class")),
                      ch("clusteredBarChart", "Milky_band", "Share of blue stars", "Share of blue stars by distance from the Milky Way", colors=["Milky_band", MILKY], sort=UP("Milky_band"))]]]]]),
        dict(key="diagram", tab="Diagram", title="Colour and light: the Hertzsprung-Russell diagram", rows=[
            [1, [[1.75, dict(kind="map", cell="HR_cell", m=["Colour index", "Light (log scale)"], series="Cell_class", title="From blue (left) to red (right), from faint (0 = as much light as the Sun) to strong (4 = 10,000 Suns)", ranges=[[-0.4, 2.2], [-1.6, 5.2]], colors=C, filter=["Cell_class", SEVEN])],
                 [1, [ch("hundredPercentStackedBarChart", "Colour_class", "Stars", "Orange and red stars here are giants, not dwarfs", series="Size_class", filter=["Size_class", list(SZ)], colors=["Size_class", SZ], also=["Colour_class", SEVEN], sort=UP("Colour_class"), **L),
                      ch("clusteredBarChart", "Colour_class", "Median light (Suns)", "Median light of a star, in Suns", filter=["Colour_class", SEVEN], colors=["Colour_class", C], units=1, sort=UP("Colour_class"))]]]]]),
        dict(key="constellations", tab="Constellations", rows=[
            [1, [[1, ch("clusteredBarChart", "Constellation", "Share of blue stars", "The bluest: about half of Crux, Canis Major and Orion", filter=["Constellation", blue], colors=["Constellation", {k: "#4F9BFF" for k in blue}])],
                 [1, ch("clusteredBarChart", "Constellation", "Share of orange and red stars", "The reddest constellations", filter=["Constellation", red], colors=["Constellation", {k: "#FF7A45" for k in red}])],
                 [1.6, heat("Constellation", "Colour_class", "Share of the constellation", "The mix of colours in the 16 constellations with the most stars", [16, 7], filter=["Constellation", big], also=["Colour_class", SEVEN], first=100, size=8)]]]]),
        dict(key="distance", tab="Distance", title="How far, and how old is the light", rows=[
            [1, [[1.3, ch("columnChart", "Distance_band", "Stars", "Stars by distance in light-years and colour", series="Colour_class", filter=["Distance_band", DIST], colors=["Colour_class", C], sort=UP("Distance_band"), **L)],
                 [1, rank(["Star", "Spectral_type"], ["Distance (light-years)", "Light in Suns"], "Distance (light-years)", "The nearest stars of the catalogue", asc=True, size=9)]]],
            [1, [[1.3, ch("clusteredColumnChart", "Light_left", "Stars", "When the light we see tonight left its star", filter=["Light_left", list(LEFT)], colors=["Light_left", LEFT], units=1, sort=UP("Light_left"))],
                 [1, ch("clusteredBarChart", "Colour_class", "Median distance (light-years)", "Median distance by colour (light-years)", filter=["Colour_class", SEVEN], colors=["Colour_class", C], units=1, sort=UP("Colour_class"))]]]]),
        dict(key="brightest", tab="Brightest", title="The brightest stars in the sky", rows=[
            [1, [[1.5, rank(["Star", "Constellation", "Spectral_type"], ["Magnitude (low is bright)", "Distance (light-years)", "Light in Suns"], "Magnitude (low is bright)", "The 49 brightest: near ones and giants far away", asc=True, filter=["Bright_band", ["1 Up to 2"]], size=9)],
                 [1, [ch("hundredPercentStackedBarChart", "Bright_band", "Stars", "Colours by magnitude: a low number is a bright star", series="Colour_class", colors=["Colour_class", C], sort=UP("Bright_band"), **L),
                      ch("donutChart", "Colour_class", "Stars", "Colours of the 49 brightest", filter=["Bright_band", ["1 Up to 2"]], colors=["Colour_class", C])]]]]]),
    ]


N = "COUNTROWS({T})"
share = lambda f: f"DIVIDE(CALCULATE({N}, KEEPFILTERS({{T}}[Colour_class] IN {{{f}}})) + 0, {N})|0.0%"
P = {"StarColours": dict(csv="stars.csv", pages=pages, title="The colours of 8,835 stars", style="prism", rows="Star rows", dims="Star,Number,Constellation,Colour_class,Size_class,Spectral_type,Bright_band,Distance_band,Light_left,Milky_band", about="The stars that people can see without a telescope, or almost: 8,835 stars with a number in the Bright Star Catalogue, which goes down to a magnitude of about 6.5. A few are fainter, down to 8. Magnitude runs backwards: a low number is a bright star. The colour comes from the spectral type, which depends on the heat of the surface: O and B are the hottest and blue, M the coolest and red. The colours of the dots are stronger than what the eye sees. This is not a fair sample of all stars. Faint stars are missing even when they are close, so giants that shine far are common here and only two red dwarfs are on the list. Distances come from the parallax. For 195 stars it is missing or its error is over 20%, and they are left out of the numbers on distance and light. The light in Suns is visible light only. Dust between the stars was not corrected, so far stars shine more than shown. The year when the light left is 2026 less the distance in light-years. The colour index is the blue magnitude less the visual one: under 0 is blue, over 1.5 is red. Variable stars were measured at different times, so some values are rough. On the diagram a dot is a small square of colour and light and shows the most common colour in it. The page Constellations ranks only those with 40 stars or more. 32 stars have no constellation in the source.", source="Wikidata (www.wikidata.org), items with an HR number in the property catalogue code, read with the Wikidata Query Service on 23 December 2026. Structured data of Wikidata are available under the Creative Commons CC0 licence. Prepared: supernovae, objects that are not stars and stars fainter than magnitude 8 left out, one item for each number, colour and size classes read from the spectral type, distance, light and place along the Milky Way calculated.",
    m=[f"Stars={N}|#,0", 'Constellations=CALCULATE(DISTINCTCOUNT({T}[Constellation]), KEEPFILTERS({T}[Constellation] <> "Not given"))|0', "Share brighter than the Sun=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Suns] > 1)), CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Suns] > 0)))|0.0%",
       "Median distance (light-years)=MEDIAN({T}[Distance_ly])|#,0", 'Red dwarfs=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Colour_class] = "7 M red"), KEEPFILTERS({T}[Size_class] = "5 Dwarf"))|0',
       "Share of blue stars=" + share('"1 O violet-blue", "2 B blue"'), "Share of orange and red stars=" + share('"6 K orange", "7 M red"'), f"Share of the constellation=DIVIDE({N}, CALCULATE({N}, REMOVEFILTERS({{T}}[Colour_class])))|0%",
       "Median light (Suns)=MEDIAN({T}[Suns])|#,0", "Light in Suns=MAX({T}[Suns])|#,0.00", "Distance (light-years)=MAX({T}[Distance_ly])|#,0.0", "Magnitude (low is bright)=MIN({T}[Magnitude])|0.00",
       "Along the Milky Way=AVERAGE({T}[Sky_x])|0.0", "Above or below it=AVERAGE({T}[Sky_y])|0.0", "Colour index=AVERAGE({T}[HR_x])|0.00", "Light (log scale)=AVERAGE({T}[HR_y])|0.0"])}
