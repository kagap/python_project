"""Round 23: the sea level at the tide gauges of the world."""
import pandas as pd
from pages1 import ch

BAND = {"0 Land": "#D3C39C", "1 Falls over 5 mm": "#8A1F12", "2 Falls": "#D9694A", "3 Rises to 2.5 mm": "#6FA3C4", "4 Rises 2.5 to 5 mm": "#2C5E8C", "5 Rises over 5 mm": "#0D1F45"}
SHORE = {"New York, USA": "#16345F", "Cuxhaven, Germany": "#2F7F86", "Honolulu, USA": "#B07A12", "Stockholm, Sweden": "#B3301E"}
FOAM = "#FBF5E4"


def pages(clean):
    d = pd.read_csv(clean / "SeaLevel.csv", keep_default_na=False, low_memory=False)
    g = d[d.Part == "Gauge"].copy()
    g["Trend_mm"] = g.Trend_mm.astype(float)
    g = g.sort_values("Trend_mm")
    ends = pd.concat([g.head(9), g.tail(9)])
    say = lambda t, size=14, **k: dict(kind="text", text=t, size=size, **k)
    return [
        dict(key="climb", tab="Climb", free=[
            [516, 88, 290, 150, dict(kind="kpi", m="Rise since 1993 (cm)", size=130, color="#B3301E", font="Georgia", label=False)],
            [812, 118, 360, 100, say("centimetres higher in 2024 than in 1993:\nthe average of the oceans,\nmeasured by satellites.", 16)],
            [545, 244, 620, 328, dict(ch("areaChart", "Year_no", "Sea level (cm)", "Yearly average of the sea level, 1993 = 0, in cm", series="Part", colors=["Part", {"Satellite year": "#16345F"}], filter=["Part", ["Satellite year"]], sort=["c", "Year_no", "Ascending"], years=[1993, 2024], labels=False), legend=False, title_size=13)]]),
        dict(key="coasts", tab="Coasts", free=[
            [84, 82, 1080, 34, say("Change of the sea level against the land, a year, 1970 to 2025. Half of the gauges rise by more than 2.3 mm a year.", 14)],
            [84, 122, 1090, 490, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Trend_band", title="", ranges=[[-180, 180], [-58, 82]], colors=BAND, axes=False)]]),
        dict(key="shores", tab="Shores", free=[
            [38, 164, 440, 120, say("New York: 36 cm up. Stockholm: 35 cm down.\nThe land under Stockholm still rises since\nthe ice of the ice age melted.", 16)],
            [500, 40, 670, 620, dict(ch("lineChart", "Year_no", "Sea level (cm)", "Yearly sea level against the average of 1905 to 1924, in cm", series="Place", colors=["Place", SHORE], filter=["Place", list(SHORE)], also=["Part", ["Yearly"]], sort=["c", "Year_no", "Ascending"], years=[1900, 2025], labels=False), title_size=13)]]),
        dict(key="extremes", tab="Extremes", free=[
            [30, 96, 740, 500, dict(ch("clusteredBarChart", "Bar_label", "Trend (mm a year)", "The nine fastest rises and falls of the sea level, 1970 to 2025, mm a year", filter=["Bar_label", list(ends.Place)], also=["Part", ["Gauge"]], colors=["Bar_label", {p: "#F0A58C" if t < 0 else "#8FC3DE" for p, t in zip(ends.Place, ends.Trend_mm)}]), ink=FOAM, muted=FOAM, title_size=13)],
            [36, 600, 930, 64, say("A tide gauge stands on the land. In Alaska the land rises and the sea seems to fall.\nIn Japan the earthquake of 2011 let parts of the coast sink at once.", 15, ink=FOAM)]]),
    ]


ONE = lambda y: f'CALCULATE(AVERAGE({{T}}[Level_cm]), KEEPFILTERS({{T}}[Part] = "Satellite year"), {{T}}[Year_no] = {y})'
CNT = lambda c: f'CALCULATE(COUNTROWS({{T}}), KEEPFILTERS({{T}}[Part] = "Gauge"){c})'
P = {"SeaLevel": dict(csv="SeaLevel.csv", pages=pages, title="The rising sea, and the coasts that rise faster", style="woodblock", rows="Data rows", dims="Part,Place,Country,Trend_band,Bar_label,Cell,Year_no,Time_no",
    about="Two ways to measure the sea. Satellites since 1993: the average level of the oceans, with the yearly swing taken out and no correction for the slow movement of the sea floor. The number on the first page compares the average of 2024 with the average of 1993; overlapping satellites were averaged. Tide gauges: poles and instruments on the coast. They measure the sea against the land, so a coast that sinks shows a faster rise and a coast that lifts shows a fall. The map has the 412 gauges with at least 40 good years from 1970 to 2025. Each trend is a straight line through the yearly averages. The sea rises at 338 of them and falls at 74. The gauges are not spread evenly: the USA and Japan have about four of ten, and Africa has very few, so the share is not a share of the coasts of the world. Years that the source flags for attention are left out; 24 gauges also have years of mean tide level that the source has corrected. In places with earthquakes the level can jump, so there a straight line is only a rough picture. On the page Shores zero is the average of 1905 to 1924. The numbers in the text compare it with the average of 2015 to 2025, for Stockholm 2015 to 2024. The reasons given for Stockholm, Alaska and Japan are general knowledge and not in the data.",
    source="Permanent Service for Mean Sea Level (PSMSL), 2026, Tide Gauge Data, retrieved 17 Dec 2026 (date of the extract) from psmsl.org/data/obtaining; Holgate and others 2013, Journal of Coastal Research 29(3). The pages name no licence and ask to be cited. Altimetry data are provided by NOAA Laboratory for Satellite Altimetry, star.nesdis.noaa.gov. Land: Natural Earth, public domain. Downloaded on 24 December 2026. Prepared: trends and averages calculated, names of places tidied.",
    m=["Sea level (cm)=AVERAGE({T}[Level_cm])|0.0", f"Rise since 1993 (cm)={ONE(2024)} - {ONE(1993)}|0.0", 'Trend (mm a year)=CALCULATE(AVERAGE({T}[Trend_mm]), KEEPFILTERS({T}[Part] = "Gauge"))|0.0',
       f"Gauges={CNT('')}|0", f"Gauges with a rising sea={CNT(', KEEPFILTERS({T}[Trend_mm] > 0)')}|0", "Longitude=AVERAGE({T}[Lon])|0.0", "Latitude=AVERAGE({T}[Lat])|0.0"])}
