"""Round 26: the French fast trains again, as Italian futurism (data and measures of round 22)."""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "round18")]
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(HERE.parent / "round22" / "pages_FastTrainsFrance.py"))
ot, NINE, Y, BASE = OLD["ot"], OLD["NINE"], OLD["Y"], OLD["P"]["FastTrainsFrance"]
NAVY, BLUE, SKY, STEEL, CREAM, ORANGE, AMBER, OXIDE = "#0C2340", "#1C5586", "#5F9BBF", "#93A9B4", "#F5EAD6", "#EF5A1A", "#F9A54C", "#8C2B10"
BAND = {"1 Under 14%": "#E4EEF0", "2 14 to 17%": "#86BAD8", "3 17 to 20%": "#FFD58F", "4 20 to 25%": "#FB9A3C", "5 25% or more": "#FF4B1A"}
CAUSE = {"Tracks and signals": BLUE, "Traffic control": ORANGE, "Outside causes": NAVY, "The train itself": AMBER, "Station work": SKY, "Passengers": OXIDE}
AXIS = ["North", "East", "South-East", "Atlantic", "Europe", "Ouigo (low cost)"]
YEARS = {str(y): (ORANGE if y == 2026 else BLUE) for y in range(2015, 2027)}
MONTH = {m: (ORANGE if m in ("06 Jun", "07 Jul") else BLUE) for m in "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")}
WORST = ["Paris to Stuttgart", "Italy to Paris", "Mâcon to Paris", "Paris to Frankfurt", "Chambéry to Paris", "Lyon to Marne-la-Vallée", "Douai to Paris", "Lyon to Marseille", "Arras to Paris", "Lyon to Lille"]
BEST = ["Zurich to Paris", "Paris to Saint-Malo", "Lausanne to Paris", "Paris to Brest", "Brest to Paris", "Paris to Reims", "Tourcoing to Bordeaux", "Reims to Paris", "Paris to Lyon", "Quimper to Paris"]
SOME = ["Zurich to Paris", "Arras to Paris", "Paris to Stuttgart", "Paris to Frankfurt", "Italy to Paris", "Paris to Barcelona", "Paris to Nice", "Paris to Marseille", "Paris to Lyon", "Paris to Lille", "Paris to Bordeaux",
        "Paris to Toulouse", "Paris to Reims", "Paris to Annecy", "Lyon to Marseille", "Lille to Marseille"]
NOW, LATE = ["Period", ["Last 12 months"]], "Late on the line"
COUNTRY, L = ["Part", ["Country"]], dict(labels=False)


def pages(clean):
    causes = ["Cause", list(CAUSE)]
    return [
        dict(key="sixth", tab="1 in 6", title="One in six came late", free=[
            [118, 252, 560, 354, dict(ch("clusteredColumnChart", "Year_no", "Late, January to September", "Share of trains that came late, the first nine months of each year", filter=COUNTRY, years=[2014, 2027]), title_size=13)],
            [930, 34, 306, 230, dict(ch("clusteredBarChart", "Axis", "Late in 2026", "Late in 2026, by group of lines", filter=["Axis", AXIS]), title_size=13)]]),
        dict(key="star", tab="Star", title="A star with its centre in Paris", free=[
            [640, 14, 600, 578, dict(kind="map", cell="Cell", m=["Longitude", "Latitude"], series="Late_band", title="Late trains on each line, October 2025 to September 2026", ranges=[[-5.9, 11.1], [41.0, 51.6]], colors=BAND, filter=["Late_band", list(BAND)],
                                     ink=CREAM, muted="#C6D6DE", card="none", title_size=13, axes=False)],
            [104, 282, 420, 330, dict(ch("clusteredBarChart", "Line", LATE, "The ten lines that are late most often", filter=["Line", WORST], also=NOW, colors=["Line", dict.fromkeys(WORST, ORANGE)]), ink=CREAM, muted="#C6D6DE", title_size=13)]]),
        dict(key="long", tab="Long or late", title="Long is not late", free=[
            [124, 188, 640, 418, dict(kind="bubble", cat="Line", m=["Trip in minutes", LATE, "Trains that ran"], series="Paris_station", title="Sixteen lines: minutes of the trip and share of late trains, last 12 months; a bigger dot has more trains", filter=["Line", SOME], also=NOW, title_size=12)],
            [926, 188, 318, 402, dict(ch("clusteredBarChart", "Line", LATE, "The ten lines that are late least often", filter=["Line", BEST], also=NOW, colors=["Line", dict.fromkeys(BEST, BLUE)], sort=["m", LATE, "Ascending"]), title_size=13)]]),
        dict(key="summer", tab="Summer", title="June and July slip", free=[
            [112, 62, 690, 556, dict(heat("Year_no", "Month_name", "Late", "Share of trains that came late, month by month", [12, 12], filter=COUNTRY, size=11, first=56), title_size=14)],
            [930, 316, 312, 272, dict(ch("clusteredColumnChart", "Month_name", "Late", "Average month, 2015 to 2026", filter=COUNTRY, colors=["Month_name", MONTH], sort=["c", "Month_name", "Ascending"], **L), title_size=13)]]),
        dict(key="blame", tab="Causes", title="Four causes", free=[
            [118, 34, 640, 568, dict(ch("hundredPercentStackedColumnChart", "Year_no", "Late trains by cause", "Causes of late trains by year, 2018 to April 2026", series="Cause", filter=causes, colors=["Cause", CAUSE], years=[2017, 2027], **L), title_size=14)],
            [902, 296, 336, 290, dict(ch("clusteredBarChart", "Cause", "Share of the cause", "All years together", filter=causes, colors=["Cause", CAUSE]), title_size=13)]]),
    ]


def late(name, x):
    return f"{name}=VAR p = {x} RETURN IF(ISBLANK(p), BLANK(), 1 - p)|0.0%"


P = {"FastTrainsFrance": dict(BASE, pages=pages, style="speed_line", about=BASE["about"].replace("A cancelled train is not", "Late is the share of trains that were not on time. The pages Star and Long or late show the lines from October 2025 to September 2026. A cancelled train is not"), m=BASE["m"] + [late("Late", ot("On_time")), late("Late, January to September", ot("On_time", NINE)), late("Late in 2026", ot("On_time", Y(2026)))])}
