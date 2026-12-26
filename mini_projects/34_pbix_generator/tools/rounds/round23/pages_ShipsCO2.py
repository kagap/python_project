"""Round 23: CO2 of large ships in Europe, a cutaway poster."""
import pandas as pd
from pages1 import ch

CARGO = ["Oil tanker", "Bulk carrier", "Container ship", "Chemical tanker", "General cargo ship", "Gas carrier", "Vehicle carrier", "Ro-ro ship"]
RULE = {"1 New design rule (EEDI)": "#7FD1B9", "2 Older ship, checked (EEXI)": "#F2C14E", "3 Older ship, estimate (EIV)": "#FF7A1A"}
GROUP = {"All other ships": "#4E948A", "Container ships": "#FF7A1A"}
NOW = ["Year_no", [2025]]
DARK = "#2A1202"


def pages(clean):
    d = pd.read_csv(clean / "ships.csv", low_memory=False)
    n = d[d.Year_no == 2025].groupby("Ship_type").Kg_mile.count()
    many = [t for t in n.index if n[t] >= 40]
    return [
        dict(key="hold", tab="Hold", free=[
            [40, 10, 300, 150, dict(kind="kpi", m="CO2 in 2025 (million tonnes)", size=104, color="#FF7A1A", font="Bahnschrift", label=False)],
            [340, 34, 330, 120, dict(kind="text", text="million tonnes of CO2\nfrom 18,091 large ships\non voyages of Europe, 2025", size=17, bold=True)],
            [232, 226, 892, 338, dict(kind="treemap", cat="Ship_type", m="CO2 in 2025 (tonnes)", title="What fills the hold: tonnes of CO2 by type of ship", card="#0A3534", ink="#FFFFFF", title_size=13)]]),
        dict(key="detour", tab="Detour", free=[
            [30, 20, 780, 514, ch("columnChart", "Year_no", "CO2 (million tonnes)", "Million tonnes of CO2 a year", series="Group", colors=["Group", GROUP], years=[2017, 2026], title_size=20)],
            [868, 204, 400, 150, dict(kind="kpi", m="Container ships, 2024 against 2023", size=100, color=DARK, font="Bahnschrift", label=False)],
            [868, 354, 390, 190, dict(kind="text", text="Container ships emitted 36.3 million\ntonnes in 2023 and 55.0 million in 2024.\nTheir number rose by only 13%.", size=17, bold=True, ink=DARK)],
            [868, 572, 390, 130, dict(kind="text", text="The reports do not say why. In that year many\nlines left the Red Sea and sailed round Africa.", size=13, ink=DARK)]]),
        dict(key="mile", tab="One mile", free=[
            [40, 8, 300, 150, dict(kind="kpi", m="Passenger ship, kg a mile", size=104, color="#F2C14E", font="Bahnschrift", label=False)],
            [330, 34, 500, 130, dict(kind="text", text="kilograms of CO2 for one nautical mile:\na passenger ship in the middle of the list.\nContainer ships come next with 531.", size=17, bold=True)],
            [430, 212, 830, 496, ch("clusteredBarChart", "Ship_type", "Kg of CO2 a mile", "Kilograms of CO2 for each nautical mile, median ship, 2025", filter=["Ship_type", many], colors=["Ship_type", {t: "#F2C14E" if t == "Passenger ship" else "#FF7A1A" for t in many}], units=1, title_size=16)]]),
        dict(key="plan", tab="Deck plan", free=[
            [50, 256, 940, 416, ch("clusteredColumnChart", "Ship_type", "Grams for a tonne and a mile", "Grams of CO2 to carry one tonne over one nautical mile, median ship, 2025", series="Design", filter=["Ship_type", CARGO], also=["Design", list(RULE)], colors=["Design", RULE], units=1, title_size=14)],
            [1004, 306, 170, 320, dict(kind="text", text="Container ships\nunder the new\ndesign rule need\n10 grams. The\nold ones: 34.", size=14, bold=True)]]),
    ]


Q = 'KEEPFILTERS({T}[Year_no] = 2025)'
C = lambda y: f'CALCULATE(SUM({{T}}[Co2_t]), {{T}}[Year_no] = {y}, {{T}}[Ship_type] = "Container ship")'
P = {"ShipsCO2": dict(csv="ships.csv", pages=pages, title="158 million tonnes: the CO2 of Europe's ships", style="cutaway", rows="Reports", dims="Ship_type,Group,Design,Report,Year_no",
    about="CO2 from the fuel of large ships on voyages to, from and between ports of the European Economic Area and in those ports, 2018 to 2025. A voyage from China to Rotterdam counts in full, so this is not the CO2 released in European waters. Companies report each ship once a year and a verifier checks it. In 2025: 158.2 million tonnes from 18,091 ships; the 1,920 ships with the most CO2, 11%, made half. The rules changed, so years are not fully comparable. Voyages between the United Kingdom and other countries outside the area left after 2020. In 2024 and 2025 a ship that changed its company can have two or more reports; they are added together. From 2025 smaller cargo ships and offshore ships from 400 gross tons report too, which raises the numbers of those types. The reports do not give the size or the year of building, so the design rule stands in for age: EEDI is the rule for new ships, EEXI and EIV are values for older ships. New ships are also bigger, and part of the gain comes from size. Averages are medians of ships with 500 hours at sea or more and a possible speed of 4 to 30 knots; grams for a tonne and a mile use values from 0.5 to 2,000. Types with fewer than 40 such ships are left out of the page One mile. Passenger ships, ferries and LNG carriers do not report grams for a tonne. One impossible report was removed (Stella Hope, 2018: 315,479 tonnes in 1,733 hours). Other mistakes of the reports can remain. The note about the Red Sea is not in the data.",
    source="THETIS-MRV, public emission reports 2018 to 2025, European Maritime Safety Agency (EMSA), https://mrv.emsa.europa.eu, files of 29 March to 24 December 2026, retrieved on 24 December 2026. The EMSA site says: reproduction is authorised, provided the source is acknowledged. Prepared: eight workbooks put into one table, names of companies and verifiers left out, speed worked out from CO2, CO2 a mile and hours at sea.",
    m=[f"CO2 in 2025 (million tonnes)=DIVIDE(CALCULATE(SUM({{T}}[Co2_t]), {Q}), 1000000)|0", f"CO2 in 2025 (tonnes)=CALCULATE(SUM({{T}}[Co2_t]), {Q})|#,0", "CO2 (million tonnes)=DIVIDE(SUM({T}[Co2_t]), 1000000)|0.0", "Ships=DISTINCTCOUNT({T}[Imo])|#,0",
       f"Container ships, 2024 against 2023=DIVIDE({C(2024)}, {C(2023)}) - 1|+0%", f"Kg of CO2 a mile=CALCULATE(MEDIAN({{T}}[Kg_mile]), {Q})|#,0", f'Passenger ship, kg a mile=CALCULATE(MEDIAN({{T}}[Kg_mile]), {{T}}[Year_no] = 2025, {{T}}[Ship_type] = "Passenger ship")|0',
       f"Grams for a tonne and a mile=CALCULATE(MEDIAN({{T}}[G_tonne_mile]), {Q})|0", f"Speed (knots)=CALCULATE(MEDIAN({{T}}[Speed_kn]), {Q})|0.0"])}
