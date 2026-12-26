"""Round 22: the fish stocked in New York State."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

FISH = {"Brook Trout": "#E8590C", "Brown Trout": "#A0622D", "Chinook Salmon": "#1C7ED6", "Cisco": "#8796A5", "Lake Trout": "#2F9E44", "Landlocked Salmon": "#D6336C", "Muskellunge": "#7950F2", "Rainbow Trout": "#12A5B8", "Steelhead": "#F2B705",          # the order of the style, which the dots of the map take
        "Coho Salmon": "#94C11F", "Tiger Muskellunge": "#B197FC", "Walleye": "#0B4F6C", "Sauger": "#FF8787", "Lake Sturgeon": "#5C7078", "Splake": "#66C2A5", "Round Whitefish": "#C9B458"}
MAIN = ["Brown Trout", "Chinook Salmon", "Steelhead", "Lake Trout", "Landlocked Salmon", "Rainbow Trout", "Brook Trout", "Muskellunge", "Coho Salmon", "Tiger Muskellunge"]
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
SIZE = {"1 Under 2 inches": "#A5D8FF", "2 2 to 3": "#1C7ED6", "3 4 to 5": "#12A5B8", "4 6 to 7": "#2F9E44", "5 8 to 9": "#F2B705", "6 10 to 11": "#E8590C", "7 12 or more": "#D6336C"}
TROUT = ["Brown Trout", "Rainbow Trout", "Brook Trout"]
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "fish.csv", keep_default_na=False, na_values=[""])
    w = d[d.Species != "Walleye"]
    top = w.groupby("Water_label").agg(n=("Fish_n", "sum")).n.nlargest(14).index
    main = {x: FISH[w[w.Water_label == x].groupby("Species").Fish_n.sum().idxmax()] for x in top}
    busy = d.groupby("County").size().nlargest(14).index
    no_w = ["Species", [s for s in sorted(d.Species.unique()) if s != "Walleye"]]
    return [
        dict(key="overview", tab="Lake", kpi=["Billion fish", "Share of walleye", "Million without walleye", "Waters", "Kinds of fish"], prec=["Billion fish", "Share of walleye", "Million without walleye"], rows=[
            [1, [[1.35, dict(kind="bubble", cat="County_dot", m=["Longitude", "Latitude", "Million without walleye"], series="County_top_fish", title="New York by county, without walleye: size is the number of fish, colour the most common one", ranges=[[-80, -71.8], [40.4, 45.2]])],
                 [1, [ch("clusteredBarChart", "Species", "Million fish", "Million fish by species, without walleye", filter=["Species", MAIN], colors=["Species", FISH]), ch("columnChart", "Year_no", "Million fish", "Million fish a year by species, without walleye", series="Species", filter=["Species", MAIN], colors=["Species", FISH], years=[2010, 2026], **L)]]]]]),
        dict(key="species", tab="Species", rows=[
            [1, [[1, ch("columnChart", "Year_no", "Million fish", "Walleye, million fish: in 2020 only 61", series="Species", filter=["Species", ["Walleye"]], colors=["Species", FISH], years=[2010, 2026])],
                 [1, ch("lineChart", "Year_no", "Million fish", "Chinook salmon, steelhead and lake trout, million a year", series="Species", filter=["Species", ["Chinook Salmon", "Steelhead", "Lake Trout"]], colors=["Species", FISH], years=[2011, 2025], sort=["c", "Year_no", "Ascending"], **L)]]],
            [1.15, [[1, heat("Species", "Year_no", "Thousand fish", "Thousand fish by species and year", [9, 15], filter=["Species", MAIN + ["Lake Sturgeon"]], size=9, first=140)]]]]),
        dict(key="waters", tab="Waters", title="Where they go", rows=[
            [1, [[1, rank(["Water_label"], ["Million fish", "Kinds of fish"], "Million fish", "All fish by water and county: Oneida Lake gets 72%")], [1, ch("clusteredBarChart", "Water_label", "Million fish", "Without walleye, coloured by the most common fish", filter=["Water_label", list(top)], also=no_w, colors=["Water_label", main])]]],
            [0.8, [[1, ch("clusteredBarChart", "County", "Entries", "Entries on the list by county", filter=["County", list(busy)], colors=["County", {c: "#0B7285" for c in busy}], units=1)], [1, dict(kind="treemap", cat="County", m="Trout and salmon", title="Trout and salmon by county")]]]]),
        dict(key="seasons", tab="Seasons", title="Spring for most, autumn for some", rows=[
            [1.1, [[1, heat("Species", "Month_name", "Share of the year", "When each fish is released: share of its fish by month", [11, 12], filter=["Species", MAIN + ["Walleye", "Cisco"]], size=9, first=150)]]],
            [1, [[1.4, ch("columnChart", "Month_name", "Million fish", "Million trout by month", series="Species", filter=["Species", TROUT], colors=["Species", FISH], sort=["c", "Month_name", "Ascending"], **L)], [1, ch("clusteredColumnChart", "Month_name", "Entries", "Entries on the list by month, all fish", colors=["Month_name", dict(zip(MON, ["#1C7ED6", "#1C7ED6", "#2F9E44", "#2F9E44", "#2F9E44", "#F2B705", "#F2B705", "#F2B705", "#E8590C", "#E8590C", "#E8590C", "#1C7ED6"]))], units=1, sort=["c", "Month_name", "Ascending"])]]]]),
        dict(key="sizes", tab="Sizes", title="How big they are", rows=[
            [1, [[1, ch("clusteredBarChart", "Species", "Median size (inches)", "Median size on the list, inches", filter=["Species", MAIN + ["Walleye", "Lake Sturgeon", "Splake"]], colors=["Species", FISH])],
                 [1.3, ch("hundredPercentStackedBarChart", "Species", "Million fish", "Share of the fish by size: almost all walleye are under 2 inches", series="Size_band", filter=["Species", MAIN + ["Walleye"]], also=["Size_band", list(SIZE)], colors=["Size_band", SIZE], **L)]]],
            [0.85, [[1, ch("columnChart", "Year_no", "Thousand fish", "Thousand trout of 12 inches or more", series="Species", filter=["Size_band", ["7 12 or more"]], also=["Species", TROUT], colors=["Species", FISH], years=[2010, 2026], **L)], [1, ch("lineChart", "Year_no", "Median size (inches)", "Median size of three trout on the list (inches)", series="Species", filter=["Species", TROUT], colors=["Species", FISH], years=[2011, 2025], sort=["c", "Year_no", "Ascending"], **L)]]]]),
    ]


F = "SUM({T}[Fish_n])"
P = {"FishStockingNY": dict(csv="fish.csv", pages=pages, title="3.2 billion fish for the waters of New York", style="trout", rows="Entries", dims="Water_label,County,Species,Family,Size_band,Month_name,Year_no",
    about="Fish released into public lakes, ponds, rivers and streams of New York State from 2011 to 2025: 39,583 entries, 20 kinds of fish and 3,218,467,812 fish. The state says that the number of fish is an estimate, not a count. The list also holds public stockings by the counties of Essex, Onondaga and Warren. Walleye make 96.6% of all fish, because nearly all of them are released under 2 inches long, by the million. That is why many charts leave them out: 108.6 million fish remain. A number of fish says nothing about how many live to be caught. An entry is one line of the list: one kind of fish of one size in one water and month. 1,176 lines are exact copies of another line. They were kept, because they may be separate releases. 21 entries have no number. The size is in inches (one inch is 2.5 centimetres). The median size counts every entry once, not every fish. 252 entries have no usable size: zero, or five sizes that cannot be right, such as a trout of 130 inches. A water is a name in a county, so a river through three counties counts three times. Spellings that differ only in capital letters were joined, other spellings were not. The circles on the map stand in the middle of the counties, not at the lakes, and only the larger ones have a name.",
    source="Fish Stocking Lists (Actual): Beginning 2011, New York State Department of Environmental Conservation, https://data.ny.gov/d/e52k-ymww, retrieved on 24 December 2026; OPEN-NY Terms of Use: the data may be used freely for lawful purposes. Middle points of the counties: U.S. Census Bureau, 2024 Gazetteer, https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.html, the file names no licence. Prepared: names of waters cleaned, sizes put into groups, impossible sizes removed.",
    m=[f"Billion fish=DIVIDE({F}, 1000000000)|0.00", f'Share of walleye=DIVIDE(CALCULATE({F}, KEEPFILTERS({{T}}[Species] = "Walleye")), {F})|0.0%', f'Million without walleye=DIVIDE(CALCULATE({F}, KEEPFILTERS({{T}}[Species] <> "Walleye")), 1000000)|#,0.0', "Waters=DISTINCTCOUNT({T}[Water_label])|#,0", "Kinds of fish=DISTINCTCOUNT({T}[Species])|0",
       f"Million fish=DIVIDE({F}, 1000000)|#,0.0", f"Thousand fish=DIVIDE({F}, 1000)|#,0", f'Trout and salmon=CALCULATE({F}, KEEPFILTERS({{T}}[Family] IN {{"Trout", "Salmon"}}))|#,0', f"Share of the year=DIVIDE({F}, CALCULATE({F}, REMOVEFILTERS({{T}}[Month_name])))|0%", "Median size (inches)=MEDIAN({T}[Size_in])|0.0", "Longitude=AVERAGE({T}[Lon])|0.00", "Latitude=AVERAGE({T}[Lat])|0.00"])}
