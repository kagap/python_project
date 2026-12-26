"""Round 22: what a county in Maryland drinks."""
import pandas as pd
from pages1 import ch
from pages2 import heat

DR = {"Beer": "#FFB52E", "Wine": "#E0457F", "Spirits": "#35C9E0", "Ready cocktails": "#8BE04E", "Soft drinks and ice": "#B388FF", "Kegs": "#FF7A4D"}
GL = {**{k: DR[k] for k in ("Spirits", "Wine", "Beer", "Ready cocktails", "Soft drinks and ice")}, "The glass": "#EADFFF"}
YR = {"2017, five months": "#7E6BB5", "2019, five months": "#35C9E0", "2026, five months": "#FF4FA3"}
CH_ = {"County stores": "#FF4FA3", "Restaurants and shops": "#35C9E0"}
SP = {"Vodka": "#5AB8FF", "Whiskey": "#FF9A3D", "Tequila and mezcal": "#8BE04E", "Liqueur": "#FF4FA3", "Rum and cachaca": "#C98B5A", "Gin": "#35E0D0", "Cognac and brandy": "#E0533D", "Other spirits": "#B388FF"}
BOT = ["1 Mini, 50 ml", "2 Pocket, 100 to 200 ml", "3 Half, 375 ml", "5 Standard, 750 ml", "6 One litre", "7 Big, 1.5 to 1.75 litres"]
MON19 = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov".split(",")
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "cocktails.csv", low_memory=False, keep_default_na=False)
    f = d[d.Part.eq("Sales") & d.Compare.ne("(other months)")].assign(Cases_n=lambda x: pd.to_numeric(x.Cases_n))
    b = f[f.Brand.ne("Other brands")].pivot_table(index=["Drink", "Brand"], columns="Compare", values="Cases_n", aggfunc="sum").fillna(0)
    b.columns = ["a", "b", "c"]
    beer, first = list(b.loc["Beer"].c.nlargest(12).index), b.groupby("Brand").c.idxmax().map(lambda q: DR[q[0]]).to_dict()
    al = b.groupby("Brand").sum()
    up, down = list((al.c - al.b).nlargest(12).index), list((al.c - al.b).nsmallest(12).index)
    rc = list(b.loc["Ready cocktails"].c.nlargest(8).index)
    five = ["Compare", list(YR)]
    yr = ["Compare", YR]
    pr = d[d.Part.eq("Product") & d.Drink.eq("Ready cocktails")].assign(x=lambda q: pd.to_numeric(q.Cases_2026)).nlargest(10, "x")
    return [
        dict(key="overview", tab="Glasses", kpi=["Cases, five months of 2026", "Change since 2019", "Canned cocktails, 2019", "Canned cocktails, 2026", "Spirits sold in county stores"], prec=["Change since 2019", "Spirits sold in county stores"], rows=[
            [1, [[1.7, dict(kind="map", cell="Dot", m=["Glass x", "Glass y"], series="Drink", title="What the county stores poured in the same five months: a dot is 500 cases", filter=["Part", ["Glass"]], ranges=[[-19, 99], [-11, 42]], colors=GL)],
                 [1, [ch("clusteredBarChart", "Drink", "Change since 2019", "Change from 2019 to 2026, except ready cocktails (almost 20 times)", filter=["Drink", ["Beer", "Wine", "Spirits", "Kegs"]], colors=["Drink", DR]), ch("clusteredColumnChart", "Compare", "Ready cocktail cases", "Ready cocktails: from 3,000 to 93,000 cases", filter=five, colors=yr, units=1, sort=["c", "Compare", "Ascending"])]]]]]),
        dict(key="cans", tab="Cans", title="The cocktail moved into a can", rows=[
            [1, [[1, ch("clusteredBarChart", "Brand", "Cases in 2026", "Ready cocktails by brand, cases in five months of 2026", filter=["Brand", rc], also=["Drink", ["Ready cocktails"]], colors=["Brand", dict.fromkeys(rc, DR["Ready cocktails"])], units=1)],
                 [1.1, ch("clusteredBarChart", "Product", "Cases of the product in 2026", "The ten best sellers in 2026", filter=["Product", list(pr.Product)], colors=["Product", dict.fromkeys(pr.Product, DR["Ready cocktails"])], units=1)]]],
            [0.9, [[1, ch("hundredPercentStackedBarChart", "Drink", "Cases in 2026", "Who sells it, 2026: beer goes out through restaurants and shops, spirits through county stores", series="Channel", filter=["Drink", ["Beer", "Wine", "Spirits", "Ready cocktails"]], colors=["Channel", CH_], **L)],
                   [1, ch("clusteredColumnChart", "Compare", "Cases, same five months", "Hard seltzers and teas, sold as beer, grew too", filter=five, also=["Kind", ["Hard seltzer and tea"]], colors=yr, units=1, sort=["c", "Compare", "Ascending"])]]]]),
        dict(key="brands", tab="Brands", title="Winners and losers", rows=[
            [1, [[1, ch("clusteredBarChart", "Brand", "Cases gained", "The biggest gains, cases in five months, 2019 to 2026", filter=["Brand", up], colors=["Brand", first], units=1)], [1, ch("clusteredBarChart", "Brand", "Cases lost", "The biggest losses, cases in five months, 2019 to 2026", filter=["Brand", down], colors=["Brand", first], units=1)]]],
            [0.9, [[1, ch("clusteredColumnChart", "Brand", "Cases, same five months", "Beer: Modelo overtook Corona", series="Compare", filter=["Brand", beer[:9]], also=five, colors=yr, **L)]]]]),
        dict(key="spirits", tab="Spirits", title="Behind the bar", rows=[
            [1, [[1.2, ch("clusteredColumnChart", "Kind", "Cases, same five months", "Tequila climbs while vodka and whiskey fall", series="Compare", filter=["Kind", list(SP)[:7]], also=five, colors=yr, **L)], [1, ch("clusteredBarChart", "Kind", "Change since 2019", "Change from 2019 to 2026", filter=["Kind", list(SP)[:7]], colors=["Kind", SP])]]],
            [1, [[1.2, ch("clusteredColumnChart", "Bottle", "Cases, same five months", "The big bottle is out, the mini is in: cases of spirits by bottle", series="Compare", filter=["Bottle", BOT], also=["Drink", ["Spirits"]], colors=yr, sort=["c", "Bottle", "Ascending"], **L)],
                 [1, ch("clusteredBarChart", "Kind", "Cases in 2026", "Spirits by kind, cases in five months of 2026", filter=["Kind", list(SP)], colors=["Kind", SP], units=1)]]]]),
        dict(key="seasons", tab="Seasons", rows=[
            [1, [[1, ch("columnChart", "Month_label", "Cases in county stores", "County stores, all months in the data: December 2017 and March 2020 stand out", series="Drink", filter=["Drink", list(DR)], also=["Part", ["Sales"]], colors=["Drink", DR], sort=["c", "Month_label", "Ascending"], **L)]]],
            [1.15, [[1, heat("Kind", "Month_name", "Against an average month of 2019", "The year 2019 by kind: 100% is an average month, January to November", [12, 11], filter=["Kind", ["Rose", "Sauvignon blanc", "Bottled mixes", "Sparkling", "Cider", "Hard seltzer and tea", "Tequila and mezcal", "Gin", "Whiskey", "Vodka", "Liqueur", "Cognac and brandy"]], also=["Month_name", MON19], size=9, first=150)]]]]),
    ]


Q = lambda c, v: f'KEEPFILTERS({{T}}[{c}] = "{v}")'
s = lambda *f: "CALCULATE(SUM({T}[Cases_n]), " + ", ".join((Q("Part", "Sales"),) + f) + ")"
Y = {y: f'{{T}}[Compare] = "{y}, five months"' for y in (2017, 2019, 2026)}
CAN = '{T}[Kind] = "Canned cocktails"'
A19 = "KEEPFILTERS({T}[Year_no] = 2019)"
P = {"CountyCocktails": dict(csv="cocktails.csv", pages=pages, title="Canned cocktails take over the bar", style="cocktail", rows="Data rows", dims="Drink,Kind,Brand,Bottle,Channel,Year_no,Month_name,Compare,Product,Part",
    about="Montgomery County in Maryland, next to Washington, sells alcohol itself: the county runs the shops for spirits and is the wholesaler for the bars, restaurants and private shops with a licence. The data count cases that left the county stores and cases sold to these businesses. They are cases, not litres or dollars: a case can be 24 cans of beer, 12 bottles of wine or six big bottles, so cases of different drinks should not be read as amounts of alcohol. Returns are counted below zero and lower the sums. The data hold only 29 months: June 2017 to February 2018, January to November 2019, four months of 2020 and June to September and November 2026. To be fair, years are compared by the same five months, June to September and November, of 2017, 2019 and 2026; nothing is known about the years between. The county sorts goods into beer, wine, spirits, kegs and other things. The rest was read from the names of the products with fixed word lists: the kind, the brand, the size of the bottle, and ready cocktails, which are cans and bottled mixes from the spirits group and a few from the wine group, such as Surfside, High Noon, Cutwater and BuzzBallz Chillers. Some products are surely in the wrong kind, and names without a known word are in Other. Hard seltzers and teas such as White Claw are brewed and stay with beer. Rose stands for rosé and pink zinfandel. Deposits, empty kegs, coupons and shop supplies were left out. A brand is shown in the colour of the drink it sells most in 2026.",
    source="Warehouse and Retail Sales, Montgomery County, MD, https://data.montgomerycountymd.gov/d/v76h-r7br, retrieved on 24 December 2026; the page names the licence Public Domain. Prepared: 364,038 monthly rows of products added up, kinds, brands and sizes read from the names, five equal months marked, dots of the glasses calculated.",
    m=[f"Cases, five months of 2026={s(Y[2026])}|#,0", f"Change since 2019=DIVIDE({s(Y[2026])}, {s(Y[2019])}) - 1|0.0%", f"Canned cocktails, 2019={s(Y[2019], CAN)}|#,0", f"Canned cocktails, 2026={s(Y[2026], CAN)}|#,0",
       "Spirits sold in county stores=DIVIDE(" + s(Y[2026], '{T}[Drink] = "Spirits"', '{T}[Channel] = "County stores"') + ", " + s(Y[2026], '{T}[Drink] = "Spirits"') + ")|0%", f"Ready cocktail cases={s('{T}[Drink] = ' + chr(34) + 'Ready cocktails' + chr(34))}|#,0",
       f"Cases, same five months={s('KEEPFILTERS({T}[Compare] <> ' + chr(34) + '(other months)' + chr(34) + ')')}|#,0", f"Cases in 2026={s(Y[2026])}|#,0", f"Cases gained={s(Y[2026])} - {s(Y[2019])}|#,0", f"Cases lost={s(Y[2019])} - {s(Y[2026])}|#,0",
       'Cases of the product in 2026=CALCULATE(SUM({T}[Cases_2026]), KEEPFILTERS({T}[Part] = "Product"))|#,0', f"Cases in county stores={s(Q('Channel', 'County stores'))}|#,0", f"Cases={s()}|#,0",
       f"Against an average month of 2019=DIVIDE({s(A19)}, DIVIDE({s(A19, 'REMOVEFILTERS({T}[Month_name])')}, 11))|0%", "Glass x=AVERAGE({T}[Dot_x])|0", "Glass y=AVERAGE({T}[Dot_y])|0"])}
