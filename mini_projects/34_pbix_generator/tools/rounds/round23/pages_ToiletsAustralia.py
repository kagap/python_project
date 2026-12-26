"""Round 23: the toilets of Australia."""
from pages1 import ch

BLUE, SKY, YEL, WHITE, INK = "#0A4FB4", "#7DB2F5", "#FFCB05", "#FFFFFF", "#101418"
SQ = {"1 No toilet": "#2E6FCC", "2 One to 4": "#BFD9FA", "3 5 to 49": "#FFFFFF", "4 50 or more": YEL}
YN = {"1 Yes": WHITE, "2 Partly": SKY, "3 No": YEL}
SYS = {"Pit": INK, "Flush": "#FFFFFF"}
ST = ["Canberra (ACT)", "New South Wales", "Northern Territory", "Queensland", "South Australia", "Tasmania", "Victoria", "Western Australia"]
k = lambda m, size, color, **q: dict(kind="kpi", m=m, size=size, color=color, font="Arial", label=False, **q)
t = lambda text, size, ink, **q: dict(kind="text", text=text, size=size, ink=ink, font="Arial", **q)
L = dict(labels=False)


def pages(clean):
    return [
        dict(key="overview", tab="Map", free=[
            [40, 96, 400, 104, k("Toilets", 76, YEL)], [40, 206, 380, 96, t("toilets on the map. But 58% of\nthe squares of 60 by 60 km\nhave none.", 16, WHITE, bold=True)],
            [440, 24, 630, 676, dict(kind="map", cell="Square", m=["East (km)", "North (km)"], series="Square_band", title="Toilets in a square of 60 by 60 km", ranges=[[-2150, 2150], [-2150, 2150]], colors=SQ, axes=False, ink=WHITE, title_size=13)]]),
        dict(key="far", tab="How far", free=[
            [44, 90, 560, 210, k("Farthest point (km)", 170, INK)], [600, 188, 460, 100, t("kilometres in a straight line\nto the nearest mapped toilet,\nin the desert of Western Australia", 17, INK, bold=True)],
            [500, 336, 560, 360, ch("clusteredBarChart", "State", "Farthest point (km)", "The farthest point in each state, km", filter=["State", ST], colors=["State", {s: INK for s in ST}], units=1, title_size=14)]]),
        dict(key="access", tab="Access", free=[
            [426, 104, 300, 130, k("Wheelchair can enter", 92, YEL)], [730, 112, 340, 110, t("can, fully. That is of the\n7,294 toilets with an answer.\nTwo in three have none.", 16, WHITE, bold=True)],
            [426, 262, 640, 430, ch("hundredPercentStackedBarChart", "State", "Toilets", "Wheelchair access, where it is noted", series="Wheelchair", filter=["Wheelchair", list(YN)], colors=["Wheelchair", YN], ink=WHITE, title_size=14, **L)]]),
        dict(key="free", tab="Price", free=[
            [44, 116, 730, 240, k("Free of charge", 190, YEL)], [56, 372, 760, 70, t("are free, of the 5,875 toilets with a note about the price", 20, WHITE, bold=True)],
            [52, 490, 1010, 214, ch("clusteredColumnChart", "State", "Paid toilets", "The 41 toilets that cost money", filter=["Payment", ["Paid"]], colors=["State", {s: BLUE for s in ST}], units=1, title_size=14)]]),
        dict(key="pit", tab="Pit or flush", free=[
            [396, 100, 660, 230, k("Pit toilets", 180, INK)], [404, 346, 640, 100, t("are pit toilets, of the 6,642 with a note\nabout the system. Nearly all others flush.", 20, INK, bold=True)],
            [396, 486, 670, 220, ch("clusteredColumnChart", "State", "Pit toilets", "Share of pit toilets, where the system is noted", colors=["State", {s: YEL for s in ST}], filter=["State", ST], ink=WHITE, title_size=14)]]),
    ]


R = 'KEEPFILTERS({T}[Part] = "Toilet")'
N = f"CALCULATE(COUNTROWS({{T}}), {R})"
share = lambda c, v: f'DIVIDE(CALCULATE(COUNTROWS({{T}}), {R}, KEEPFILTERS({{T}}[{c}] = "{v}")), CALCULATE(COUNTROWS({{T}}), {R}, KEEPFILTERS({{T}}[{c}] <> "Not stated")))'
P = {"ToiletsAustralia": dict(csv="ToiletsAustralia.csv", pages=pages, title="This way: 20,646 toilets of Australia", style="pictogram", rows="Sum rows", dims="State,Access,Payment,Wheelchair,Baby_table,System,Next_toilet,Part",
    about="The 20,646 toilets of Australia in OpenStreetMap, the free map made by volunteers, on 24 December 2026. Toilets marked as private, closed or only for some people are left out, and so are 29 on islands far from the coast. Toilets for customers (1,386) are in. The map is not complete: a toilet that nobody has drawn is not here, above all in small remote places. So the distances are to the nearest toilet on the map, and the real way can be shorter. They are straight lines; the road is longer. The farthest point was searched on a grid of 5 km: it lies in the desert of Western Australia, near 23.0 south and 124.4 east. Men's and women's rooms are sometimes drawn as two toilets. The next toilet in the table Details is the nearest one more than 100 metres away. Most toilets have no note about access, price or system, so each share counts only the toilets with a note: 7,294 for wheelchairs, 5,875 for the price, 6,642 for the system. Volunteers choose what they note, so these shares are not a survey. In small states they rest on few toilets: in the Northern Territory 58 have a note about the system. The map has 2,263 squares of 60 by 60 km; a square on the coast counts when its middle is on land or a toilet is in it.",
    source="© OpenStreetMap contributors, https://www.openstreetmap.org/copyright, retrieved with the Overpass API on 24 December 2026, Open Database License (ODbL) 1.0. The table in this report is made from that database and is under the same licence. Outlines of the states: Natural Earth 1:50m, https://www.naturalearthdata.com, public domain. The planned source, the National Public Toilet Map of the government, could not be used: data.gov.au was closed until 4 January 2027. Prepared: state, distance to the next toilet and square of the map worked out from the position; tags put into groups.",
    m=[f"Toilets={N}|#,0", "Farthest point (km)=MAX({T}[Km_far])|0", f"Wheelchair can enter={share('Wheelchair', '1 Yes')}|0%", f"Free of charge={share('Payment', 'Free')}|0.0%", f"Pit toilets={share('System', 'Pit')}|0%",
       f'Paid toilets=CALCULATE(COUNTROWS({{T}}), {R}, KEEPFILTERS({{T}}[Payment] = "Paid"))|0', "Median km to the next toilet=MEDIAN({T}[Km_next])|0.00", "East (km)=AVERAGE({T}[East])|0", "North (km)=AVERAGE({T}[North])|0"])}
