"""Round 25: the Himalaya climbs again, as a woodcut that is climbed page by page (data, measures and texts of round 17)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch, ratio

BLUE, RED, SNOW = "#17315C", "#CE3320", "#FFFFFF"
DECADES = ["1905 to 1949", "1950s", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s"]
EIGHT = ["Annapurna I", "Dhaulagiri I", "Kangchenjunga", "Makalu", "Everest", "Manaslu", "Lhotse", "Cho Oyu"]
CAUSES = ["Avalanche", "Fall", "Altitude sickness", "Other illness", "Disappearance", "Exhaustion", "Exposure and cold", "Falling rock or ice", "Other", "Crevasse", "Icefall collapse", "Unknown"]
HEIGHTS = ["1 Under 5,000 m", "2 5,000 to 5,999 m", "3 6,000 to 6,999 m", "4 7,000 to 7,999 m", "5 8,000 m and over"]
NATIONS = ["Nepal", "USA", "China", "India", "UK", "Russia"]
some = lambda col, vals, base, **hot: [col, {v: hot["hot"] if v in hot["on"] else base for v in vals}]
txt = lambda t, size=13, **k: dict(kind="text", text=t, size=size, **k)
white = dict(ink=SNOW, muted=SNOW)
BYDEC = ["c", "Decade", "Ascending"]


def pages(clean):
    return [
        dict(key="valley", tab="Valley", free=[
            [446, 404, 500, 300, ch("clusteredColumnChart", "Climb_year", "Climbers", "Climbers by year: 4,102 in 2025, the most so far (2026 is not complete)", years=[1949, 2027], labels=False, units=1)],
            [962, 440, 306, 264, ch("clusteredColumnChart", "Decade", "Share of women", "Women: 1 in 7 in the 2020s", filter=["Decade", DECADES[3:]], colors=some("Decade", DECADES, BLUE, hot=RED, on=["2020s"]), sort=BYDEC)]]),
        dict(key="icefall", tab="Icefall", free=[
            [146, 232, 370, 130, txt("Avalanches and falls took six in ten.\nWhere the height is known, most died\nbelow 7,000 metres: 690 of 1,153.", 14, ink=SNOW)],
            [574, 46, 650, 376, ch("clusteredBarChart", "Death_cause", "Deaths", "What they died of", filter=["Death_cause", CAUSES], colors=some("Death_cause", CAUSES, BLUE, hot=RED, on=["Avalanche"]), units=1) | dict(title_size=14)],
            [650, 482, 586, 206, ch("clusteredBarChart", "Death_height", "Deaths", "How high they were, if known", filter=["Death_height", HEIGHTS], sort=["c", "Death_height", "Descending"], units=1) | dict(title_size=14)]]),
        dict(key="camp", tab="High camp", free=[
            [150, 160, 600, 440, ch("clusteredBarChart", "Peak", "Death rate", "Died above base camp, share of climbers, eight main peaks over 8,000 m", filter=["Peak", EIGHT], colors=some("Peak", EIGHT, SNOW, hot="#F0705C", on=["Annapurna I"])) | dict(white, title_size=13)],
            [772, 180, 210, 90, txt("of the climbers on\nAnnapurna I died there,\nall years together", 12, ink=SNOW, align="right")],
            [896, 410, 366, 294, ch("clusteredBarChart", "Peak", "Share with a summit", "Share that reached the summit", filter=["Peak", EIGHT], colors=some("Peak", EIGHT, BLUE, hot=RED, on=["Annapurna I"]))]]),
        dict(key="ridge", tab="Ridge", free=[
            [150, 160, 440, 260, ch("clusteredColumnChart", "Decade", "Death rate", "Death rate above base camp", filter=["Decade", DECADES[1:]], sort=BYDEC, colors=some("Decade", DECADES, SNOW, hot="#F0705C", on=["2020s"])) | dict(white, title_size=13)],
            [300, 372, 966, 334, ch("clusteredColumnChart", "Decade", "Share with a summit", "", sort=BYDEC, colors=some("Decade", DECADES, BLUE, hot=RED, on=["2020s"])) | dict(size=12)]]),
        dict(key="summit", tab="Summit", free=[
            [146, 206, 300, 80, txt("Only 221 of them were made\nwithout bottled oxygen.", 14, ink=SNOW, bold=True)],
            [990, 24, 272, 250, ch("clusteredBarChart", "Nation", "Summits", "Everest summits by nation", filter=["Nation", NATIONS], also=["Peak", ["Everest"]], colors=some("Nation", NATIONS, SNOW, hot=SNOW, on=[]), units=1) | white],
            [410, 404, 700, 300, ch("clusteredColumnChart", "Climb_year", "Summits", "Summits of Everest by year: none in 2015, the year of the earthquake", filter=["Peak", ["Everest"]], years=[1952, 2027], labels=False, units=1)]]),
    ]


P = {"HimalayaClimbs": dict(csv="himalaya.csv", title="Climbing the Himalaya: summits and deaths, 1905 to 2026", style="woodcut", pages=pages, date="", rows="Climber rows",
    dims="Peak,Height_class,Season,Nation,Role,Sex,Age_band,Oxygen,Death_cause,Death_height,Side,Decade",
    about="The expeditions to the peaks of the Nepal Himalaya in the Himalayan Database, started by the journalist Elizabeth Hawley, as of 10 December 2026. A row is one person on one expedition, so somebody who went ten times is counted ten times. The database covers Nepal and the peaks on its borders: K2, Nanga Parbat and the other mountains of Pakistan are not in it. The share of success is the number of people with a summit divided by the people who climbed above base camp; the rate of death is the deaths above base camp divided by the same number. A summit counts once for a person and an expedition. The autumn and winter of 2026 are not complete. Early expeditions are known less well, and hired climbers were written down less carefully than members in the past. No names of people are in this report; the nation is the citizenship, and the first one if there are two. The rate of death is a rate for a climber on one expedition, not for a life of climbing. The altitude scale at the left edge is drawn to scale in metres; the places of the camps on it are only a picture.",
    source="The Himalayan Database (https://www.himalayandatabase.com), the free public download, retrieved on 23 December 2026. Copyright of the Himalayan Database; the website gives no licence for reuse, so please go to the source for the data itself. Prepared: members, expeditions and peaks joined, codes turned into words, names, exact ages and expedition codes left out.",
    m=["Climbers=COUNTROWS({T})|#,0", "Summits=SUM({T}[Summit_count])|#,0", "Share with a summit=" + ratio("Summit_count", "Above_camp") + "|0.0%", "Deaths=SUM({T}[Death_count])|#,0", "Death rate=" + ratio("Death_above", "Above_camp") + "|0.00%",
       "Expeditions=DISTINCTCOUNT({T}[Expedition])|#,0", "Peaks tried=DISTINCTCOUNT({T}[Peak])|#,0", 'Share of women=DIVIDE(CALCULATE(COUNTROWS({T}), {T}[Sex] = "Women"), COUNTROWS({T}))|0.0%',
       'Summits with oxygen=DIVIDE(CALCULATE(SUM({T}[Summit_count]), {T}[Oxygen] = "With bottled oxygen"), SUM({T}[Summit_count]))|0.0%', "Height (m)=MAX({T}[Height_m])|#,0"])}
