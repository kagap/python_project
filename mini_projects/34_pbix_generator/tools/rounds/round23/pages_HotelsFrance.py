"""Round 23: the classified places to stay in France."""
from pages1 import ch

WINE, ROSE, PINK, GOLD, MINT, PLUM, CREAM = "#6B1631", "#C2476B", "#E58FA6", "#C8963E", "#3E7F73", "#3F0E20", "#FFF5E9"
STARS = {"1 star": PINK, "2 stars": ROSE, "3 stars": WINE, "4 stars": ROSE, "5 stars": PINK}
KIND = {"Campsite": MINT, "Hotel": WINE, "Holiday apartments": GOLD, "Holiday village": ROSE, "Leisure park": "#8E6C8A", "Hostel": PINK}
LEAD = {"Campsites lead": MINT, "Hotels lead": WINE, "Others lead": GOLD}
BIG = ["Auvergne-Rhône-Alpes", "Bourgogne-Franche-Comté", "Brittany", "Centre-Val de Loire", "Corsica", "Grand Est", "Hauts-de-France", "Normandy", "Nouvelle-Aquitaine", "Occitanie", "Paris region", "Pays de la Loire", "Provence and Riviera"]
k = lambda m, size, color, **q: dict(kind="kpi", m=m, size=size, color=color, font="Georgia", align="center", label=False, **q)
t = lambda text, size, ink, **q: dict(kind="text", text=text, size=size, ink=ink, align="center", font="Georgia", **q)


def pages(clean):
    return [
        dict(key="overview", tab="Facade", free=[
            [360, 178, 560, 400, ch("clusteredColumnChart", "Stars", "Classified places", "Places to stay by number of stars", filter=["Stars", list(STARS)], colors=["Stars", STARS], units=1, sort=["c", "Stars", "Ascending"], title_size=14)],
            [360, 580, 560, 42, t("Two stars balance four, and one star balances five.", 13, PLUM, italic=True)],
            [152, 398, 150, 50, k("Classified places", 26, CREAM)], [152, 450, 150, 56, t("hotels, campsites\nand other places", 10, CREAM)],
            [978, 398, 150, 50, k("Million guests", 26, CREAM, prec=True)], [978, 450, 150, 56, t("million guests can\nsleep there at once", 10, CREAM)]]),
        dict(key="beds", tab="Beds", free=[
            [404, 96, 472, 460, ch("donutChart", "Kind", "Guests", "", colors=["Kind", KIND], legend=False, units=1)],
            [585, 296, 110, 62, dict(k("Million guests", 28, "#6B1530", prec=True), card="#FFF5E9")], [585, 352, 110, 26, dict(t("million guests", 9, "#6B1530"), card="#FFF5E9")],
            [142, 232, 170, 74, k("Share in campsites", 40, MINT)], [142, 310, 170, 110, t("of the room for\nguests is at\n5,696 campsites", 13, PLUM)],
            [968, 232, 170, 74, k("Share in hotels", 40, WINE)], [968, 310, 170, 110, t("of the room for\nguests is in\n13,271 hotels", 13, PLUM)]]),
        dict(key="map", tab="Map", free=[
            [364, 90, 552, 516, dict(kind="map", cell="Square", m=["East of centre (km)", "North of centre (km)"], series="Leader", title="Who can take the most guests in each square of 20 by 20 km", ranges=[[-580, 580], [-580, 540]], colors=LEAD, axes=False)],
            [142, 464, 174, 56, k("Guests in Paris", 28, WINE)], [142, 524, 174, 90, t("guests can sleep in\nthe city of Paris, nine\nin ten in hotels", 11, PLUM)],
            [964, 464, 174, 56, k("Guests in Vendée", 28, MINT)], [964, 524, 174, 90, t("guests can sleep in the\nVendée, by the sea, nine\nin ten at campsites", 11, PLUM)]]),
        dict(key="mirror", tab="Mirror", free=[
            [140, 104, 951, 596, dict(kind="barChart", cat="Region", m=["Hotel guests", "Campsite guests"], title="", filter=["Region", BIG], legend=False, units=1, sort=["m", "Campsite guests", "Descending"])]]),
    ]


G = lambda *f: "CALCULATE(SUM({T}[Guest_n])" + "".join(f", KEEPFILTERS({{T}}[{c}] = \"{v}\")" for c, v in f) + ")"
ALL = 'CALCULATE(SUM({T}[Guest_n]), REMOVEFILTERS({T}[Kind]))'
P = {"HotelsFrance": dict(csv="HotelsFrance.csv", pages=pages, title="Hotels of France: a world in perfect balance", style="symmetry", rows="Sum rows", dims="Kind,Stars,Region,Department,Group_kind,Class_year,Part",
    about="Every place to stay in France that had an official class on 24 December 2026: 21,403 hotels, campsites, holiday apartments, holiday villages, leisure parks and hostels, with room for 4,456,146 guests. The class goes from one to five stars, is asked for by the owner and is valid for five years. So a place without a class is not here, however good it is, and flats and rooms of private hosts are not in this list. Guests means the number of people a place can take, not the people who came. 123 hostels and 31 natural camping areas have no stars and are left out of the chart of stars. The stars look balanced only when all kinds are added up: 977 places with one star and 933 with five, 4,540 with two and 4,677 with four. The map shows squares of 20 by 20 km in European France; the colour says which group can take the most guests there, not how many. Places are drawn at the centre of their commune, or of their postcode where the name of the commune did not match (about 4 in 100). The page Mirror shows the 13 regions in Europe; the overseas regions are in Details. The year is the year of the decision about the class, not the year of opening.",
    source="Hébergements touristiques classés en France, Atout France, https://www.data.gouv.fr/datasets/59c36c6a88ee3826d5998a35, retrieved on 24 December 2026, Licence Ouverte (open licence of the French state). Centres of communes, departments and regions: API Découpage administratif, https://geo.api.gouv.fr, retrieved on the same day. Prepared: names, addresses and web sites of the places left out, kinds and some regions translated, position of the commune added, squares of the map added up; four wrong or special postcodes were put in their department by hand.",
    m=["Classified places=CALCULATE(COUNTROWS({T}), KEEPFILTERS({T}[Part] = \"Place\"))|#,0", "Guests=SUM({T}[Guest_n])|#,0", "Million guests=DIVIDE(SUM({T}[Guest_n]), 1000000)|0.00",
       f"Share in campsites=DIVIDE({G(('Kind', 'Campsite'))}, {ALL})|0%", f"Share in hotels=DIVIDE({G(('Kind', 'Hotel'))}, {ALL})|0%", f"Guests in Paris={G(('Department', 'Paris'))}|#,0", f"Guests in Vendée={G(('Department', 'Vendée'))}|#,0",
       f"Hotel guests=-1 * {G(('Kind', 'Hotel'))}|#,0;#,0", f"Campsite guests={G(('Kind', 'Campsite'))}|#,0;#,0", "East of centre (km)=AVERAGE({T}[East])|0", "North of centre (km)=AVERAGE({T}[North])|0"])}
