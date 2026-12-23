"""Round 21: recalls of vehicles in the United States."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SYS = {"Air bags": "#FF4D6D", "Seats and belts": "#FF9EC4", "Brakes": "#FF8A1F", "Engine and speed control": "#B388FF", "Fuel system": "#FFD53D", "Electrical system": "#35B7FF", "Power train": "#4ADE80", "Steering": "#D49A6A", "Suspension, wheels, tires": "#A9B8C9", "Body, doors, latches": "#2DD4BF", "Lights, windows, cameras": "#D3F26A", "Other equipment": "#7C8CF8"}
SIZE = {"1 Under 100": "#2DD4BF", "2 100 to 999": "#4ADE80", "3 1,000 to 9,999": "#D3F26A", "4 10,000 to 99,999": "#FFD53D", "5 100,000 to 999,999": "#FF8A1F", "6 A million or more": "#FF4D6D"}
RAIN = ("#35B7FF", "#FF8A1F", "#4ADE80", "#FF4D6D", "#B388FF", "#FFD53D", "#2DD4BF", "#FF9EC4", "#D49A6A", "#D3F26A")
MAKERS = ["Ford", "General Motors", "Chrysler (FCA)", "Honda", "Toyota", "Nissan", "Volkswagen", "Hyundai", "Kia", "BMW", "Subaru", "Tesla", "Mazda", "Mercedes-Benz", "Mitsubishi"]
M = ["Maker", {m: RAIN[i % 10] for i, m in enumerate(MAKERS)}]
FIX = {"Fixed with software": "#35B7FF", "Fixed another way": "#FFD53D"}
BANG = {"Exploding inflators": "#FF4D6D", "Another problem": "#4ADE80"}
R = ["Part", ["Recall"]]
L = dict(labels=False)
DEC = dict(series="Decade", colors=["Decade", {"1980s": "#B388FF", "1990s": "#FFD53D", "2000s": "#4ADE80", "2010s": "#35B7FF", "2020s": "#FF8A1F"}])


def pages(clean):
    d = pd.read_csv(clean / "carrecalls.csv", keep_default_na=False, low_memory=False)
    big = list(d[d.Part == "Recall"].astype({"Vehicles_n": int}).nlargest(30, "Vehicles_n").Recall_no)
    return [
        dict(key="overview", tab="Garage", kpi=["Recalls", "Million vehicles", "Median recall (vehicles)", "Recalls of a million or more", "Repaired 2015-2024"], prec=["Repaired 2015-2024"], rows=[
            [1.75, [[1.75, dict(kind="map", cell="Dot", m=["Across", "Up"], series="System", title="What was wrong with the car: each dot is a million recalled vehicles, 1966 to 2026", filter=["Part", ["Dot"]], ranges=[[-12, 112], [-2, 43]], colors=SYS)],
                    [1, ch("clusteredBarChart", "System", "Million vehicles", "Million vehicles by the part that failed", filter=R, colors=["System", SYS])]]],
            [1, [[1, ch("columnChart", "Year_no", "Million vehicles", "Million vehicles recalled in a year, by the size of the recall (2026 to 18 December)", series="Size_band", filter=R, colors=["Size_band", SIZE], years=[1965, 2027], **L)]]]]),
        dict(key="makers", tab="Makers", rows=[
            [1, [[1, ch("clusteredBarChart", "Maker", "Million vehicles", "Million vehicles recalled by maker since 1966", filter=["Maker", MAKERS], colors=M)],
                 [1.75, heat("Maker", "System", "Million vehicles", "Which maker, which part: million vehicles", [15, 12], filter=["Maker", MAKERS], first=110, size=7)]]],
            [0.62, [[1, ch("columnChart", "Year_no", "Recalls", "Recalls of Ford by year: 146 in 2025 is far above any other year", filter=["Maker", ["Ford"]], also=["Decade", ["1990s", "2000s", "2010s", "2020s"]], **DEC, years=[1989, 2027], units=1)]]]]),
        dict(key="giants", tab="Giants", title="The giants and the air bags", rows=[
            [1, [[1.45, rank(["Problem", "Maker", "Year_no", "Recall_no"], ["Vehicles"], "Vehicles", "The 30 biggest recalls: the largest one was answered with a sticker", filter=["Recall_no", big], size=9)],
                 [1, [ch("clusteredColumnChart", "Year_no", "Million vehicles", "Air bag inflators that can explode: million vehicles by year", series="Inflator", filter=["Inflator", ["Exploding inflators"]], colors=["Inflator", BANG], years=[2012, 2027]),
                      ch("clusteredColumnChart", "Size_band", "Recalls", "Most recalls are small", filter=["Size_band", list(SIZE)], colors=["Size_band", SIZE], units=1, sort=["c", "Size_band", "Ascending"]),
                      ch("clusteredColumnChart", "Size_band", "Million vehicles", "But most vehicles are in the large ones (million)", filter=["Size_band", list(SIZE)], colors=["Size_band", SIZE], sort=["c", "Size_band", "Ascending"])]]]]]),
        dict(key="risks", tab="New risks", title="New risks and new repairs", rows=[
            [1, [[1, ch("clusteredColumnChart", "Year_no", "Software share", "Recalls repaired with new software: from 6% in 2014 to 20% in 2025", filter=R, years=[2004, 2027])],
                 [1, ch("columnChart", "Year_no", "Park outside", "Recalls with the advice to park outside, because the parked car can burn", filter=["Park_outside", ["Yes"]], **DEC, years=[2012, 2027], units=1)]]],
            [1.15, [[1.6, heat("System", "Decade", "Share of the decade", "Share of the recalls of each decade: electrical faults came, brakes and steering went", [12, 7], filter=R, first=180, size=9)],
                 [1, ch("columnChart", "Year_no", "Over the air", "Recalls repaired over the air, without a visit", filter=["Over_the_air", ["Yes"]], **DEC, years=[2013, 2027], units=1)]]]]),
        dict(key="repairs", tab="Repairs", title="Were they repaired? Recalls of 2015 to 2024", rows=[
            [1.15, [[1, ch("clusteredBarChart", "Maker", "Repaired 2015-2024", "Share of the recalled vehicles repaired, by maker", filter=["Maker", MAKERS], colors=M)],
                 [1, ch("clusteredBarChart", "System", "Repaired 2015-2024", "Share of the recalled vehicles repaired, by part", filter=R, colors=["System", SYS])]]],
            [0.8, [[1, ch("clusteredColumnChart", "Software", "Repaired 2015-2024", "Software is repaired more often", filter=["Software", list(FIX)], colors=["Software", FIX])], [1, ch("clusteredColumnChart", "Inflator", "Repaired 2015-2024", "Air bags that can explode lag behind", filter=["Inflator", list(BANG)], colors=["Inflator", BANG])],
                 [1.5, ch("clusteredColumnChart", "Year_no", "Repaired 2015-2024", "Repaired by the year of the recall", filter=R, years=[2014, 2025])]]]]),
    ]


Q = 'KEEPFILTERS({T}[Part] = "Recall")'
C = lambda x, *f: f"CALCULATE({x}, {Q}" + "".join(f", KEEPFILTERS({k})" for k in f) + ")"
N = "COUNTROWS({T})"
P = {"CarRecallsUSA": dict(csv="carrecalls.csv", pages=pages, title="Back to the garage: a billion recalled vehicles", style="garage", rows="Count rows", dims="Maker,Problem,System,Size_band,Software,Over_the_air,Park_outside,Do_not_drive,Inflator,Decade,Year_no,Recall_no,Part",
    about="Every recall of vehicles in the database of the United States road safety agency NHTSA from 1966 to 18 December 2026: 26,640 recalls of cars, trucks, buses, motorhomes, trailers and motorcycles. Recalls of tires, child seats and loose equipment that were filed apart are left out. The numbers of all recalls add up to 1,027 million vehicles, but this is not a number of different cars: a car recalled three times counts three times. Each recall is counted once, whatever the number of models in it, and the number is the count of vehicles that may have the fault, not of those that have it. Every recall has one main part, given by the agency; here 42 parts are joined into 12 groups. In the drawing of the car a dot is a million vehicles, rounded for each group; its place in the car is only a picture. The largest recall, Ford in 1981 with 21 million vehicles, was a notice: owners got a sticker with a warning to put inside the car. More recalls do not have to mean worse cars, because the rules and the attention of the agency changed. Names of makers are those of today in the database, so old companies can stand under a new name, and small firms are together as another maker. Repaired with software, over the air and exploding inflators were found with keywords in the texts, so a few are wrong. The mark for parking outside first appears on a recall of 2015, so older recalls for fires do not have it. Repaired means the completion rate that makers reported, weighted by vehicles, for recalls received from 2015 to 2024; newer recalls are still running. Three impossible rates over 100% were left out.",
    source="Recalls Data, National Highway Traffic Safety Administration, U.S. Department of Transportation, https://data.transportation.gov/d/6axg-epim, retrieved on 23 December 2026; licence on the page: Public Domain U.S. Government. Checked against the flat recall files of NHTSA (static.nhtsa.gov/odi/ffdd/rcl), which give the same number of vehicles for every recall that is in both. Prepared: groups of parts, makers, size bands and keyword marks added, some old titles in the list of giants written out.",
    m=[f"Recalls={C(N)}|#,0", f"Million vehicles=DIVIDE({C('SUM({T}[Vehicles_n])')}, 1000000)|#,0.0", f"Vehicles={C('SUM({T}[Vehicles_n])')}|#,0", f"Median recall (vehicles)={C('MEDIAN({T}[Vehicles_n])')}|#,0", f"Recalls of a million or more={C(N, '{T}[Vehicles_n] >= 1000000')}|#,0",
       f"Repaired 2015-2024=DIVIDE({C('SUM({T}[Fixed_n])')}, {C('SUM({T}[Rated_n])')})|0.0%", f"Software share=DIVIDE({C(N, '{T}[Software] = ' + chr(34) + 'Fixed with software' + chr(34))}, {C(N)})|0%",
       "Park outside=" + C(N, '{T}[Park_outside] = "Yes"') + "|0", "Over the air=" + C(N, '{T}[Over_the_air] = "Yes"') + "|0", f"Share of the decade=DIVIDE({C(N)}, CALCULATE({N}, {Q}, REMOVEFILTERS({{T}}[System])))|0%", "Across=AVERAGE({T}[Dot_x])|0.0", "Up=AVERAGE({T}[Dot_y])|0.0"])}
