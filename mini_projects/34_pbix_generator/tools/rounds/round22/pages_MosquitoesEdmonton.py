"""Round 22: the mosquito traps of Edmonton."""
import pandas as pd
from pages1 import ch
from pages2 import heat

AREA = {"Edge of the city": "#FF9F45", "Inside the city": "#8BE05A", "Outside the city": "#4FC3F7"}
KIND = {"Aedes vexans": "#FF6B81", "Culiseta inornata": "#4FC3F7", "Aedes flavescens": "#FFE066", "Other Aedes": "#FF9F45", "Other species": "#5FE3C0", "Not identified": "#A79FC4"}
MON = {"05 May": "#8BE05A", "06 Jun": "#5FE3C0", "07 Jul": "#FFE066", "08 Aug": "#FF9F45", "09 Sep": "#E58BFF"}
BAND = {"1 Dry: under 200 mm": "#FF9F45", "2 Middle": "#8BE05A", "3 Wet: 280 mm or more": "#4FC3F7"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "mosquitoes.csv", low_memory=False, keep_default_na=False)
    a = d[(d.Part == "Light") & (d.Sex == "Female")]
    halves = sorted(h for h in d.Half.unique() if h[:2] in ("05", "06", "07", "08", "09"))
    a = a.assign(Mosquitoes_n=a.Mosquitoes_n.astype(float))
    named = a[~a.Species.str.contains("not given|Not identified|legs")]
    top = list(named.groupby("Species").Mosquitoes_n.sum().nlargest(12).index)
    kind = a.drop_duplicates("Species").set_index("Species").Kind
    light, lightc, co2, ys = ["Part", ["Light"]], ["Part", ["Light catch"]], ["Part", ["CO2", "CO2 catch"]], [1989, 2024]
    both = ["Part", ["Light", "Light catch"]]
    fem = ["Kind", list(KIND)]
    return [
        dict(key="overview", tab="The swamp", title="The swamp", kpi=["Mosquitoes caught", "Traps emptied", "Females per catch", "Worst catch of one trap", "Share of Aedes vexans"], prec=["Share of Aedes vexans"], rows=[
            [1, [[1, dict(kind="bubble", cat="Map_label", m=["Longitude", "Latitude", "Females per catch"], series="Area", title="Where the traps stood: a bigger dot caught more females at a time", filter=lightc, ranges=[[-114.2, -112.9], [53.2, 53.85]])],
                 [1.15, [ch("clusteredColumnChart", "Year_no", "Females per catch", "Boom and bust: females per catch, 1990 to 2023", filter=both, years=ys, **L), ch("clusteredBarChart", "Area", "Females per catch", "Traps at the edge of the city caught the most", filter=both, colors=["Area", AREA], units=1)]]]]]),
        dict(key="season", tab="Season", title="A short, wild summer", rows=[
            [1.15, [[1, heat("Half", "Year_no", "Share of the year", "When the females came: share of the catch of each year, by half of the month (%)", [10, 34], filter=light, also=["Half", halves], size=8, first=95)]]],
            [1, [[1.2, ch("clusteredColumnChart", "Half", "Females per catch", "Females per catch: late July is the peak", filter=["Half", halves], also=both, units=1, sort=["c", "Half", "Ascending"])], [1, ch("hundredPercentStackedColumnChart", "Month_name", "Females", "Who flies when", series="Kind", filter=["Month_name", list(MON)], also=light, colors=["Kind", KIND], sort=["c", "Month_name", "Ascending"], **L)]]]]),
        dict(key="species", tab="Species", rows=[
            [1, [[1, ch("clusteredBarChart", "Species", "Females", "Females by species: one species makes 70% of the catch", filter=["Species", top], also=light, colors=["Species", {s: KIND[kind[s]] for s in top}], units=1)],
                 [1.25, [ch("hundredPercentStackedColumnChart", "Year_no", "Females", "Aedes vexans takes over in the boom years", series="Kind", filter=light, also=fem, colors=["Kind", KIND], years=ys, **L),
                         ch("clusteredColumnChart", "Year_no", "Females", "A newcomer: Culex pipiens is named in these traps only since 2019", filter=["Species", ["Culex pipiens"]], also=light, years=[2009, 2024], units=1)]]]]]),
        dict(key="rain", tab="Rain", title="Rain makes mosquitoes, 2000 to 2023", rows=[
            [1, [[1.3, dict(kind="bubble", cat="Year_text", m=["Rain, May to August (mm)", "Females per catch", "Females per catch"], series="Rain_band", title="Every dot is a summer: dry ones are quiet, wet ones can explode", filter=["Rain_band", list(BAND)])],
                 [1, [ch("clusteredColumnChart", "Rain_band", "Average summer", "Females per catch in an average summer", filter=["Rain_band", list(BAND)], colors=["Rain_band", BAND], units=1, sort=["c", "Rain_band", "Ascending"]),
                      ch("columnChart", "Year_no", "Rain, May to August (mm)", "Rain from May to August (mm)", series="Rain_band", filter=["Part", ["Rain"]], colors=["Rain_band", BAND], years=[1999, 2024], **L)]]]]]),
        dict(key="co2", tab="CO2 traps", title="Newer traps with carbon dioxide, 2021 to 2026", rows=[
            [1, [[1, ch("clusteredColumnChart", "Year_no", "Females per CO2 catch", "2026 broke the record of these traps", filter=co2, years=[2020, 2027], units=1)], [1, ch("columnChart", "Year_no", "Females in CO2 traps", "Females by species group", series="Kind", filter=["Part", ["CO2"]], also=fem, colors=["Kind", KIND], years=[2020, 2027], **L)]]],
            [1, [[1.2, heat("Half", "Year_no", "Females per CO2 catch", "Females per catch by half of the month", [10, 6], filter=co2, also=["Half", halves], size=9, first=95)], [1, ch("clusteredColumnChart", "Year_no", "Females in CO2 traps", "Culex pipiens in the CO2 traps", filter=["Species", ["Culex pipiens"]], also=["Part", ["CO2"]], years=[2020, 2027], units=1)]]]]),
    ]


def s(c, part, extra=""):
    return f'CALCULATE(SUM({{T}}[{c}]), KEEPFILTERS({{T}}[Part] = "{part}"){extra})'


FE = ', KEEPFILTERS({T}[Sex] = "Female")'
FREE = ", REMOVEFILTERS({T}[Species], {T}[Kind], {T}[Sex])"
# the filter on Part of a chart may leave only one of the two parts, so both sums set it themselves
F = lambda m, p: f'CALCULATE([{m}], {{T}}[Part] = "{p}")'
C = lambda m, p: f'CALCULATE([{m}], {{T}}[Part] = "{p} catch"{FREE})'
P = {"MosquitoesEdmonton": dict(csv="mosquitoes.csv", pages=pages, title="Edmonton's million mosquitoes", style="buzz", rows="Sum rows", dims="Area,Kind,Species,Sex,Month_name,Half,Rain_band,Year_no,Trap,Part",
    about="The city of Edmonton in Canada has hung light traps for mosquitoes every summer since 1990 and counts what is inside about once a week. The main part of this report uses these traps from May 1990 to October 2023: 1,055,986 mosquitoes in 6,072 catches. A catch is one trap emptied on one day. The numbers show how active mosquitoes were near the traps, not how many live in the city. Light does not attract all species equally. The number of traps changed from 5 to 17 and many moved, so the report compares females per catch. Only females bite, and males were not named by species. Females here means all females, also of species that seldom bite people, so the numbers differ from the averages the city publishes. Rows that the city marks as no data were left out, 238 of the light traps and 315 of the CO2 traps. Catches with nothing inside seem to be written down only in later years, so older averages may be a little too high. One date, 8 April 1992, was read as 4 August, the missing Tuesday of that summer. The traps with carbon dioxide are another method that catches many more mosquitoes, so the two kinds are never added together. A few of their numbers in August 2026 are decimals in the source. Rain is the mean of three weather stations. A link between rain and mosquitoes is no proof, because heat and the control work of the city matter too.",
    source="Mosquito Trap Data, https://data.edmonton.ca/d/dg7f-ubac, and CO2 Mosquito Trap Data, https://data.edmonton.ca/d/uezh-cisn, City of Edmonton, under the City of Edmonton Open Data Terms of Use: https://www.edmonton.ca/sites/default/files/public-files/assets/Web-version2.1-OpenDataAgreement.pdf. Weather Data (Daily), Environment Canada, https://data.edmonton.ca/d/s4ws-tdws, Open Government Licence - Canada: http://open.canada.ca/en/open-government-licence-canada. All retrieved on 24 December 2026. Prepared: added up by trap, day and species; old and new names of a genus joined.",
    m=[f"Mosquitoes caught={s('Mosquitoes_n', 'Light')}|#,0", f"Traps emptied={s('Catch_n', 'Light catch')}|#,0", f"Females={s('Mosquitoes_n', 'Light', FE)}|#,0",
       f"Females per catch=DIVIDE({F('Females', 'Light')}, {C('Traps emptied', 'Light')})|#,0", 'Worst catch of one trap=MAXX(SUMMARIZE(FILTER({T}, {T}[Part] = "Light" && {T}[Sex] = "Female"), {T}[Trap_key], {T}[Date]), [Females])|#,0',
       f"Share of Aedes vexans=DIVIDE(CALCULATE([Females], KEEPFILTERS({{T}}[Species] = \"Aedes vexans\")), [Females])|0.0%",
       f"Share of the year=100 * DIVIDE([Females], CALCULATE([Females], REMOVEFILTERS({{T}}[Half], {{T}}[Month_name])))|0",
       "Rain, May to August (mm)=SUM({T}[Rain_mm])|0", f"Average summer=AVERAGEX(VALUES({{T}}[Year_no]), [Females per catch])|#,0",
       f"Females in CO2 traps={s('Mosquitoes_n', 'CO2', FE)}|#,0", f"Females per CO2 catch=DIVIDE({F('Females in CO2 traps', 'CO2')}, CALCULATE(SUM({{T}}[Catch_n]), {{T}}[Part] = \"CO2 catch\"{FREE}))|#,0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
