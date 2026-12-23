"""Round 20: recalls of consumer products in the United States."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

H = {"Fire and burns": "#F47B20", "Cuts and blows": "#1976D2", "Choking and suffocation": "#E03E3E", "Falls": "#2EAD6B", "Strangling and entrapment": "#9560CC", "Electric shock": "#FFC800", "Crash": "#19B5C9", "Lead": "#7D8AA5", "Poisoning and chemicals": "#7BAB34", "Magnets and button batteries": "#E0389A",
     "Tip-over": "#A8703A", "Drowning": "#3F51B5", "Carbon monoxide": "#4E5A66", "Not stated": "#C9D2DE"}
KIND = {"Toys and games": "#E03E3E", "Bikes, ATVs and scooters": "#1976D2", "Baby gear": "#FF7B9C", "Clothing and jewelry": "#9560CC", "Furniture": "#A8703A", "Lights and candles": "#FFB400", "Kitchen": "#2EAD6B", "Electronics and batteries": "#19B5C9", "Sport and outdoors": "#7BAB34", "Garden and power tools": "#F47B20",
        "Heating and cooling": "#D9534F", "Home and appliances": "#5C7CFA", "Medicine and chemicals": "#E0389A", "Smoke alarms and safety": "#4E5A66", "Other products": "#C9D2DE"}
MAKER = {"China": "#E03E3E", "United States": "#1976D2", "Taiwan": "#2EAD6B", "Mexico": "#F47B20", "Vietnam": "#FFB400", "India": "#9560CC", "Canada": "#FF7B9C", "Japan": "#19B5C9", "Italy": "#7BAB34", "Another country": "#8FA3BF", "Several countries": "#5C7CFA", "Not stated": "#D5DCE6"}
REP = {"Deaths mentioned": "#E03E3E", "Incidents or injuries": "#F47B20", "Nothing reported": "#2EAD6B"}
SIZE = {"1 Under 1,000": "#A5D65A", "2 1,000 to 9,999": "#4FD1B5", "3 10,000 to 99,999": "#5DB8FF", "4 100,000 to 999,999": "#C08BF0", "5 A million or more": "#FF5D7A"}
NEW = {"Magnets and button batteries": "#E0389A", "Strangling and entrapment": "#9560CC", "Tip-over": "#A8703A", "Lead": "#7D8AA5"}


def pages(clean):
    d = pd.read_csv(clean / "recalls.csv")
    since = ["Decade", ["2000s", "2010s", "2020s"]]
    big = list(d.nlargest(26, "Units").Recall_no)
    return [
        dict(key="overview", tab="Recalls", kpi=["Recalls", "Recalls in 2026", "Recalls of a million or more", "Recalls that mention deaths", "China's share in 2026"], prec=["China's share in 2026"], rows=[
            [1, [[1, ch("columnChart", "Year_no", "Recalls", "Recalls by year and danger: 2026 is the record", series="Hazard", colors=["Hazard", H], years=[1973, 2026], labels=False)]]],
            [0.72, [[1.5, ch("clusteredColumnChart", "Kind", "Recalls in 2026", "What was recalled in 2026", colors=["Kind", KIND], units=1)], [1, ch("donutChart", "Reports", "Recalls", "Had anything happened? Recalls since 2000", colors=["Reports", REP], filter=["Reports", list(REP)], also=since)]]]]),
        dict(key="products", tab="Products", rows=[
            [1, [[1, ch("clusteredBarChart", "Kind", "Recalls", "Recalls by kind of product since 1973", colors=["Kind", KIND], units=1)],
                 [1.75, heat("Kind", "Hazard", "Recalls", "What is dangerous in which product", [15, 14], first=150, size=7)]]]]),
        dict(key="dangers", tab="Dangers", rows=[
            [1, [[1, ch("clusteredBarChart", "Hazard", "Recalls", "Recalls by main danger since 1973", colors=["Hazard", H], units=1)],
                 [1.3, ch("hundredPercentStackedColumnChart", "Decade", "Recalls", "How the dangers changed: share of the recalls of each decade", series="Hazard", colors=["Hazard", H], labels=False, sort=["c", "Decade", "Ascending"])]]],
            [0.8, [[1, ch("columnChart", "Year_no", "Recalls", "Four dangers that came or went: lead in 2007, magnets, button batteries, strangling and tip-overs now", series="Hazard", filter=["Hazard", list(NEW)], colors=["Hazard", NEW], years=[2000, 2026], labels=False)]]]]),
        dict(key="made", tab="Made in", title="Where the recalled products were made", rows=[
            [1, [[1.4, ch("clusteredColumnChart", "Year_no", "Share made in China", "Share of the recalls made in China, by year", years=[2003, 2026])], [1, ch("clusteredBarChart", "Maker", "Recalls", "Recalls by country of manufacture", colors=["Maker", MAKER], units=1)]]],
            [1.05, [[1, heat("Kind", "Maker", "Recalls", "Which product comes from where", [15, 12], first=150, size=7)]]]]),
        dict(key="giants", tab="Giants", title="The biggest recalls and what they offered", rows=[
            [1, [[1.6, rank(["Product", "Year_no", "Made_in"], ["Units recalled"], "Units recalled", "The biggest recalls, pieces", filter=["Recall_no", big], size=9)],
                 [1, [ch("clusteredColumnChart", "Size_band", "Recalls", "Recalls by number of pieces, if known", filter=["Size_band", list(SIZE)], colors=["Size_band", SIZE], sort=["c", "Size_band", "Ascending"], units=1),
                      ch("columnChart", "Decade", "Recalls", "What the buyer got, if stated (since 2010)", series="Offer", filter=["Offer", ["Refund", "Repair", "Replacement", "A choice"]], also=["Decade", ["2010s", "2020s"]], sort=["c", "Decade", "Ascending"], units=1)]]]]]),
    ]


P = {"ProductRecalls": dict(csv="recalls.csv", pages=pages, title="Dangerous goods: 10,144 product recalls in the USA", style="toybox", rows="Recall rows", dims="Kind,Hazard,Maker,Reports,Offer,Size_band,Decade",
    about="Every recall of consumer goods announced by the United States Consumer Product Safety Commission from June 1973 to 17 December 2026: toys, furniture, tools, clothes, bicycles and so on. Food, medicines on prescription, cars and cosmetics belong to other agencies. More recalls do not have to mean more dangerous goods: they also follow the rules, the work of the agency and the growth of sellers on the internet. The kind of product and the main danger were assigned by the author with keyword rules from the title, the product type and the hazard text; when a recall names several dangers, the first that fits the list counts, and a few are wrong. The country of manufacture is missing for most recalls before 2003, so shares of countries are shown from 2003. The agency gives notes on injuries for nearly all recalls only from 2000. Deaths mentioned means that the note speaks of a death; some of these deaths concern similar products of other firms or are not proven to be caused by the product. The number of pieces is the first number that the notice gives for the United States and is missing for 1,617 recalls; propane gas, counted in gallons, was left out of it. Some goods were recalled again under a new notice and count twice, so the pieces must not be added up as different goods.",
    source="U.S. Consumer Product Safety Commission, Recall Retrieval Web Services, saferproducts.gov, all recalls downloaded on 23 December 2026. Data of a United States federal agency; the answer of the service names no licence, and the policy page of the agency could not be opened by the program that downloaded the data. Prepared: kind, danger, country, size band and decade added.",
    m=["Recalls=COUNTROWS({T})|#,0", "Recalls in 2026=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Year_no] = 2026))|#,0", "Recalls of a million or more=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Units] >= 1000000))|#,0",
       'Recalls that mention deaths=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Reports] = "Deaths mentioned"))|#,0',
       "China's share in 2026=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Year_no] = 2026), KEEPFILTERS({T}[Maker] = \"China\")), CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Year_no] = 2026)))|0%",
       'Share made in China=DIVIDE(CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Maker] = "China")), COUNTROWS({T}))|0%', "Units recalled=SUM({T}[Units])|#,0"])}
