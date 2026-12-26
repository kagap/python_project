"""Round 23: Swiss pollen as sheets of a herbarium."""
import pandas as pd
from pages1 import ch
from pages2 import heat

PLANT = {"Hazel": "#C58A2B", "Alder": "#7A3E57", "Ash": "#3F6F8F", "Birch": "#2F7D5B", "Beech": "#C4472F", "Oak": "#5A4630", "Grasses": "#8AA12F"}
HOW = {"Counted by hand, until 2022": "#C4472F", "Counted by a machine, since 2023": "#3F6F8F"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "pollen.csv", keep_default_na=False)
    ten = sorted(x for x in d.Ten_days.unique() if x != "(all)")
    st = sorted(d[d.Part == "Ten days"].Station.unique())
    text = lambda t, **k: dict(kind="text", text=t, **k)
    return [
        dict(key="overview", tab="Calendar", title="What flies when", free=[
            [60, 336, 1060, 310, dict(ch("areaChart", "Day_no", "Grains on an average day", "", series="Plant", filter=["Part", ["Calendar"]], colors=["Plant", PLANT], years=[1, 280], sort=["c", "Day_no", "Ascending"], **L), legend=False, axes=False)]]),
        dict(key="birch", tab="Birch", title="One day of birch", free=[
            [560, 96, 540, 150, dict(kind="kpi", m="Highest birch count", size=104, color="#2F7D5B", font="Segoe Script", label=False)],
            [566, 238, 540, 76, text("grains of birch pollen in every cubic metre of air:\nBuchs in the Rhine valley, 21 April 1992, average of 24 hours", size=14)],
            [560, 346, 550, 346, dict(ch("clusteredBarChart", "Station", "Birch pollen in an average year", "Birch pollen in an average year, 2003 to 2022", filter=["Station", st], units=1), title_size=15)]]),
        dict(key="beech", tab="Beech", title="All or nothing", free=[
            [50, 262, 1070, 436, dict(ch("columnChart", "Year_no", "Beech pollen in a year", "Beech pollen in a year, average of the stations", series="Method", filter=["Plant", ["Beech"]], colors=["Method", HOW], years=[1989, 2027], **L), title_size=15)],
            [60, 176, 480, 76, text("2020: 3,904. 2021: 5.", size=26, bold=True, ink="#A8321E")]]),
        dict(key="grasses", tab="Grasses", title="Summer climbs the mountain", free=[
            [312, 122, 812, 490, dict(heat("Place", "Ten_days", "Share of the grass pollen", "", [13, 18], filter=["Part", ["Ten days"]], also=["Plant", ["Grasses"]], size=8, first=190))],
            [326, 618, 780, 76, text("Half of the grass pollen of Lugano is over by 30 May.\nDavos, 1,316 m higher, gets there on 27 June: four weeks later.", size=17)]]),
    ]


V = lambda agg, part, extra="": f'CALCULATE({agg}({{T}}[Grains]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'
BI = ', KEEPFILTERS({T}[Plant] = "Birch")'
P = {"PollenSwitzerland": dict(csv="pollen.csv", pages=pages, title="Swiss pollen: the year in the air", style="herbarium", rows="Data rows", dims="Plant,Station,Method,Year_no,Ten_days,Part",
    about="The pollen of seven plants in the air of Switzerland: hazel, alder, ash, birch, beech, oak and grasses, measured by MeteoSwiss since 1969 (Basel first, the other stations later). The unit is grains in a cubic metre of air, as an average of one day; the sum of a year adds up the averages of its days. Until 2022 people counted the grains under a microscope. Since 1 January 2023 a machine does it, and MeteoSwiss says that the two series can differ in level and should be used separately. So the calendar, the birch page and the grass page use only the years until 2022, and the beech page shows the machine years in another colour. The calendar, the averages for birch and the grass page use the 13 stations that worked in all the years 2003 to 2022; Payerne started in 2018 and Sion in 2023. In the calendar each day is the average of all stations and years, smoothed over seven days. In winter fewer stations counted, so January is less certain. The beech page shows the average of the stations that have a sum for the year: 11 to 13 until 2017, 14 until 2022, 15 since 2023. In 2020 beech gave little pollen in Lucerne (44) but a lot at the 13 other stations. On the grass page a cell is the share of the pollen of April to September that fell in ten days (the column with the name of the month is the 1st to 10th, b the 11th to 20th, c the rest); the day when half of the pollen of the year is over is the median of 20 years. Ragweed is not part of the open data, and neither are personal allergy levels: this report is not medical advice. Station PJU has data but no entry in the list of stations and was left out. The plants are drawn freely and are not made for identification.",
    source="Source: MeteoSwiss, pollen stations, measured values, Federal Office of Meteorology and Climatology, https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-pollen, retrieved on 24 December 2026; licence CC BY 4.0 (https://opendatadocs.meteoswiss.ch/general/terms-of-use). Prepared: daily and yearly files of 15 stations joined, averages by day of the year and by ten days, the 100 highest days of each plant. MeteoSwiss does not endorse this report.",
    m=[f"Grains on an average day={V('SUM', 'Calendar')}|#,0", f"Highest birch count={V('MAX', 'Record', BI)}|#,0", f"Highest count in a day={V('MAX', 'Record')}|#,0", f"Birch pollen in an average year={V('AVERAGE', 'Year', BI + ', KEEPFILTERS({T}[Year_no] >= 2003), KEEPFILTERS({T}[Year_no] <= 2022)')}|#,0",
       f"Beech pollen in a year={V('AVERAGE', 'Year', ', KEEPFILTERS({T}[Plant] = ' + chr(34) + 'Beech' + chr(34) + ')')}|#,0", f"Share of the grass pollen=DIVIDE({V('SUM', 'Ten days')}, CALCULATE(SUM({{T}}[Grains]), KEEPFILTERS({{T}}[Part] = \"Ten days\"), REMOVEFILTERS({{T}}[Ten_days])))|0%"])}
