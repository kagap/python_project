"""Round 19: geomagnetic storms since 1932, the condition for auroras away from the poles."""
from pages1 import ch
from pages2 import heat, rank

L = dict(labels=False)
G = {"3 G1 minor": "#3DF5A0", "4 G2 moderate": "#FFC94D", "5 G3 strong": "#FF8F5C", "6 G4 severe": "#FF5C8A", "7 G5 extreme": "#D77BFF"}
ALL = {"1 Quiet": "#4A5AA8", "2 Active": "#2FBFD0", **G}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MC = ["#4DB8FF", "#5FA0FF", "#3DF5A0", "#3DF5A0", "#9ADF6A", "#FFC94D", "#FF8F5C", "#FFC94D", "#FF7AC8", "#FF7AC8", "#9D8CFF", "#6F8BFF"]
MONTHS = {f"{i + 1:02d} {m}": c for i, (m, c) in enumerate(zip(MON, MC))}
DEC = {f"{y}s": c for y, c in zip(range(1930, 2030, 10), ["#4DB8FF", "#2FE0D0", "#3DF5A0", "#9ADF6A", "#FFC94D", "#FF8F5C", "#FF5C8A", "#FF7AC8", "#D77BFF", "#9D8CFF"])}
SEA = {"Around the equinoxes": "#3DF5A0", "In between": "#FFC94D", "Around the solstices": "#4DB8FF"}


def pages(clean):
    st, big = ["Level", list(G)], ["Level", ["6 G4 severe", "7 G5 extreme"]]
    return [
        dict(key="overview", tab="Storms", kpi=["Days", "Storm days", "Share of storm days", "Severe or extreme days", "Extreme days"], prec=[], rows=[
            [1.2, [[1, ch("columnChart", "Year", "Days", "Storm days by year and strength: the Sun's eleven-year beat", series="Level", filter=st, colors=["Level", G], years=[1932, 2026], **L)]]],
            [1, [[1, ch("clusteredBarChart", "Level", "Days", "All the days since 1932 by their strongest three hours", units=1, sort=["c", "Level", "Ascending"], colors=["Level", ALL])], [1, ch("clusteredColumnChart", "Month_name", "Share of storm days", "Share of storm days by month: spring and autumn win", colors=["Month_name", MONTHS])]]]]),
        dict(key="seasons", tab="Seasons", rows=[
            [1, [[1.7, heat("Month_name", "Decade_text", "Share of storm days", "Share of storm days by month and decade", [11, 10], first=80, size=10)], [1, [ch("clusteredColumnChart", "Season_kind", "Share of storm days", "Around the equinoxes storms are far more frequent", colors=["Season_kind", SEA], sort=["m", "Share of storm days", "Descending"]), ch("clusteredColumnChart", "Month_name", "Severe or extreme days", "Severe and extreme days by month", units=1, colors=["Month_name", MONTHS])]]]]]),
        dict(key="decades", tab="Decades", rows=[
            [1, [[1, ch("clusteredColumnChart", "Decade_text", "Share of storm days", "Share of storm days by decade: the 1950s and the quiet 2010s", colors=["Decade_text", DEC])], [1, ch("clusteredColumnChart", "Decade_text", "Extreme days", "Extreme days (G5) by decade", units=1, colors=["Decade_text", DEC])]]],
            [1, [[1, ch("lineChart", "Year", "Average activity (ap)", "Average activity of the year (index ap)", years=[1932, 2026], **L)], [1, ch("hundredPercentStackedColumnChart", "Decade_text", "Days", "The storms of each decade by strength", series="Level", filter=st, colors=["Level", G], **L)]]]]),
        dict(key="giants", tab="Greatest", title="The greatest storms", rows=[
            [1, [[1.2, rank(["Day_text", "Level"], ["Day's activity (ap)", "Highest Kp", "Storm hours"], "Day's activity (ap)", "The strongest days since 1932", filter=big)], [1, [ch("columnChart", "Year", "Days", "Severe and extreme days by year", series="Level", filter=big, colors=["Level", G], years=[1932, 2026], **L), ch("clusteredColumnChart", "Level", "Average storm hours", "The stronger the storm, the longer it lasts in the day (hours)", filter=st, colors=["Level", G])]]]]]),
        dict(key="years", tab="Years", title="Year by year", rows=[
            [1, [[1.2, rank(["In_year"], ["Storm days", "Severe or extreme days", "Storm hours", "Average activity (ap)"], "Storm days", "The stormiest years")], [1, rank(["In_year"], ["Storm days", "Average activity (ap)"], "Storm days", "The quietest years", asc=True)]]]]),
    ]


P = {
    "Aurora": dict(csv="aurora.csv", pages=pages, title="Aurora weather: geomagnetic storms since 1932", style="polaris", rows="Day rows", dims="Level,Decade_text,Season_kind,Month_name,In_year,Day_text", date="Date",
        about="This is about the weather that makes auroras, not about auroras seen. When the wind from the Sun shakes the magnetic field of the Earth, the northern and southern lights grow and can be seen further from the poles; whether anyone saw them depends on darkness, clouds and place, which are not in the data. The Kp index measures the shaking for every three hours from 0 to 9, from observatories at middle latitudes. A day is a row and takes the level of its strongest three hours: 5 is a minor storm (G1), 6 moderate (G2), 7 strong (G3), 8 up to 9 minus severe (G4) and 9 extreme (G5), the scale of the US Space Weather Prediction Center. A storm day has at least three hours with Kp 5 or more, and storm hours count every such three-hour window. The index ap is the same thing on an even scale, averaged over the day. Days are in universal time, and a storm over midnight counts on both days. The data end on 22 December 2026, the 1930s begin in 1932, and the newest values are quick-look values that may still be corrected.",
        source="Kp and ap index, Geomagnetic Observatory Niemegk, GFZ Helmholtz Centre for Geosciences (https://kp.gfz.de), licence CC BY 4.0, retrieved on 23 December 2026. Matzka, J., Stolle, C., Yamazaki, Y., Bronkalla, O. and Morschhauser, A. (2021), The geomagnetic Kp index and derived indices of geomagnetic activity, Space Weather, doi:10.1029/2020SW002641. Prepared: three-hour values joined into days, storm levels, months and decades added.",
        m=["Days=COUNTROWS({T})|#,0", "Storm days=SUM({T}[Storm_flag])|#,0", "Share of storm days=DIVIDE(SUM({T}[Storm_flag]), COUNTROWS({T}))|0.0%", "Severe or extreme days=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Kp_max] > 7.99))|#,0", "Extreme days=SUM({T}[Extreme_flag])|#,0",
           "Average activity (ap)=AVERAGE({T}[Ap_mean])|0.0", "Day's activity (ap)=MAX({T}[Ap_mean])|0", "Highest Kp=MAX({T}[Kp_max])|0.0", "Storm hours=SUM({T}[Storm_windows]) * 3|#,0", "Average storm hours=AVERAGE({T}[Storm_windows]) * 3|0.0"]),
}
