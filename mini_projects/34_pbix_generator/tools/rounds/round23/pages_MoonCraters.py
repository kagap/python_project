"""Round 23: craters of the Moon."""
from pages1 import ch

INK, DIM = "#F1F3F5", "#A9AFB6"
THIN = "Segoe UI Light"
AGE = {"1 Pre-Nectarian": "#5D6369", "2 Nectarian": "#7A8188", "3 Lower Imbrian": "#989EA5", "4 Upper Imbrian": "#B6BBC0", "5 Eratosthenian": "#D6D9DC", "6 Copernican": "#FFFFFF"}
SIDE = {"Far side": "#E3E6E9", "Near side": "#6C737A"}
WHO = ["Germany", "American", "France", "Great Britain", "Soviet", "Italy", "Greek", "Russia", "Netherlands", "Austria"]


def kpi(m, size, color=INK, align="left"):
    return dict(kind="kpi", m=m, size=size, color=color, font=THIN, label=False, align=align)


def text(t, size=13, ink=DIM, **kw):
    return dict(kind="text", text=t, size=size, ink=ink, **kw)


def pages(clean):
    return [
        dict(key="near", tab="Near side", free=[
            [368, 10, 700, 700, dict(kind="map", cell="Point", m=["Across", "Up"], series="Size", colors={"5 20 to 50 km": "#A3AAB1", "6 50 to 100 km": "#D9DCE0", "7 100 km and more": "#FFFFFF"}, filter=["Part", ["Big crater"]], also=["Side", ["Near side"]], title="", axes=False, legend=False, ranges=[[-1.03, 1.03], [-1.03, 1.03]])],
            [36, 160, 330, 90, kpi("Craters", 46)], [36, 250, 300, 100, text("craters of 1 km and more were marked by hand on both sides of the Moon", 14)],
            [36, 390, 300, 90, kpi("Craters under 2 km", 46)], [36, 480, 290, 60, text("of them are narrower than 2 km", 14)],
            [36, 590, 290, 90, text("The disc shows the 2,812 craters of 20 km and more that face the Earth. White dots are 100 km and more. The empty places are the dark plains of lava.", 11)]]),
        dict(key="far", tab="Far side", free=[
            [30, 350, 1060, 350, dict(ch("columnChart", "Strip_no", "Craters of 5 km and more", "Craters of 5 km and more by longitude, in strips of 10 degrees (0 = the middle of the side we see)", series="Side", filter=["Part", ["Count"]], colors=["Side", SIDE], years=[-180, 180], labels=False), title_size=11)],
            [740, 262, 160, 74, kpi("Far side against near side", 44)], [900, 284, 186, 56, text("as many craters of 5 km and more as on the near side", 11)]]),
        dict(key="depth", tab="Depth", free=[
            [190, 110, 620, 580, dict(kind="map", cell="Point", m=["Width (km)", "Depth (km)"], series="Part", colors={"Depth": "#FFFFFF"}, legend=False, filter=["Part", ["Depth"]], title="Depth in km by width in km, 1,805 measured craters", title_size=12, ink=INK, muted=INK, ranges=[[0, 240], [0, 5.5]])],
            [850, 130, 230, 100, kpi("Depth of small craters", 64, INK, "right")], [830, 230, 250, 80, text("of its width: the depth of a middle crater under 10 km", 13, align="right")],
            [850, 350, 230, 100, kpi("Depth of big craters", 64, INK, "right")], [830, 450, 250, 80, text("of its width: the depth of a middle crater of 50 to 100 km", 13, align="right")]]),
        dict(key="age", tab="Age", free=[
            [0, 10, 352, 700, dict(kind="map", cell="Point", m=["Across", "Up"], series="Age", filter=["Part", ["Age"]], also=["Side", ["Near side"]], colors=AGE, title="", axes=False, legend=False, ranges=[[0, 1.02], [-1.02, 1.02]])],
            [430, 130, 660, 420, dict(ch("clusteredBarChart", "Age", "Craters with a known age", "Dated craters by period, the oldest first", filter=["Part", ["Age"]], colors=["Age", AGE], sort=["c", "Age", "Ascending"]), title_size=12)],
            [434, 580, 640, 100, text("70% of the 1,675 dated craters belong to the two oldest periods. The half disc shows the dated craters on the eastern half of the near side, in the same shades.", 13)]]),
        dict(key="names", tab="Names", free=[
            [34, 116, 640, 370, dict(ch("columnChart", "Decade", "Named craters", "Names by the decade of approval", series="Side", filter=["Part", ["Name"]], colors=["Side", SIDE], sort=["c", "Decade", "Ascending"], labels=False), title_size=12)],
            [710, 116, 380, 370, dict(ch("clusteredBarChart", "Named_after", "Named craters", "Named after people from (words of the source)", filter=["Named_after", WHO], colors=["Named_after", {w: "#C9CED3" for w in WHO}]), title_size=12)]]),
    ]


N = 'CALCULATE(SUM({T}[Craters_n]), KEEPFILTERS({T}[Part] = "Count")%s)'
SMALL = ', KEEPFILTERS({T}[Size] = "1 1 to 2 km")'
WIDE = ', KEEPFILTERS({T}[Size] >= "3")'
ON = lambda s: WIDE + f', KEEPFILTERS({{T}}[Side] = "{s}")'
DEEP = lambda c: f'CALCULATE(MEDIAN({{T}}[Depth_share]), KEEPFILTERS({{T}}[Part] = "Depth"), {c})'
P = {"MoonCraters": dict(csv="craters.csv", pages=pages, title="The Moon: 1.3 million craters", style="silver_moon", rows="Rows", dims="Part,Side,Size,Age,Named_after,Continent,Decade",
    about="Three lists of craters of the Moon. The first is the database of Stuart Robbins: 1,296,796 craters of 1 km and more, marked by hand on pictures and height maps of two spacecraft, the American LRO and the Japanese Kaguya. The author calls it about complete from 1 to 2 km upwards, so the smallest class is an undercount in places. Craters cut into older ones and the very largest basins are partly judgement. The near side is the half between 90 degrees west and 90 degrees east; the Moon wobbles, so a little more can be seen from the Earth. The discs show the Moon from straight above the middle of a side. The Moon in the background of the pages is drawn from the positions and widths of 36,377 craters of 8 km and more; depth and light there are an artist's view, and the light and dark areas show how many craters there are, not the colour of the ground. The second list, of the Lunar and Planetary Institute, gives measured depths, mostly from 1974, almost all on the near side, and the age of 1,675 craters by geological period. Four depths of more than 30% of the width look like errors and were left out. Older periods lasted longer, and which craters were dated was a choice, so the page Age is not a rate of impacts. The third list holds the 1,615 official names of craters. The year is the year of approval, and the origin of the person is given in the words of the source, so that American and United States, Soviet and Russia stand side by side. Smaller craters with a letter, such as Abbe H, are not counted as names. In the table 3,342 big craters carry a name because an official crater of a similar place and size exists; this match was made by computer.",
    source="Moon Crater Database v1, S. J. Robbins 2018, USGS Astrogeology, https://astrogeology.usgs.gov/search/map/moon_crater_database_v1_robbins; the page names no terms, USGS data are in the public domain. Gazetteer of Planetary Nomenclature, IAU and USGS, https://planetarynames.wr.usgs.gov, public domain. Lunar Impact Crater Database, Losiak and others 2009, revised 2015, Lunar and Planetary Institute, https://www.lpi.usra.edu/scientific-databases/, CC BY 4.0. All retrieved on 24 December 2026. Prepared: craters counted by size, side and longitude, places on the disc calculated, names matched to big craters.",
    m=[f"Craters={N % ''}|#,0", f"Craters under 2 km=DIVIDE({N % SMALL}, {N % ''})|0%", f"Craters of 5 km and more={N % WIDE}|#,0", f"Far side against near side=DIVIDE({N % ON('Far side')}, {N % ON('Near side')})|0.0×", "Across=AVERAGE({T}[Disc_x])|0.00", "Up=AVERAGE({T}[Disc_y])|0.00",
       "Width (km)=AVERAGE({T}[Diameter_km])|0", "Depth (km)=AVERAGE({T}[Depth_km])|0.0", f"Depth of small craters={DEEP('KEEPFILTERS({T}[Diameter_km] < 10)')}|0%", f"Depth of big craters={DEEP('KEEPFILTERS({T}[Diameter_km] >= 50 && {T}[Diameter_km] < 100)')}|0%",
       'Craters with a known age=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Age"))|#,0', 'Named craters=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = "Name"))|#,0'])}
