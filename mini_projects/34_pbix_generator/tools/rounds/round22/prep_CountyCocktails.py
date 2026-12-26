"""Round 22: the clean table of the alcohol sales of Montgomery County. python -I prep_CountyCocktails.py RAW_DIR CLEAN_DIR"""
import warnings
import sys
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore", "This pattern")
RAW, CLEAN = Path(sys.argv[1]) / "CountyCocktails", Path(sys.argv[2])
d = pd.concat([pd.read_csv(RAW / f"{y}.csv", keep_default_na=False, dtype=str) for y in (2017, 2018, 2019, 2020, 2026)])
for c in ("rtl_sales", "whs_sales", "calendar_year", "cal_month_num"):
    d[c] = pd.to_numeric(d[c])
d = d[d.item_type.isin(["BEER", "WINE", "LIQUOR", "KEGS", "NON-ALCOHOL"])]
n = d.item_description.str.upper().str.replace(r"\s+", " ", regex=True).str.strip()
d["n"], T = n, d.item_type
has = lambda r: n.str.contains(r, regex=True)
strong = T.eq("LIQUOR")
can = (T.isin(["LIQUOR", "WINE"]) & has(r"SURFSIDE|HIGH NOON|CUTWATER|SUPER LYTE|BUZZBALL")) | (strong & has(r"\bRTD\b|355 ?ML|12 ?OZ|120Z|\bCANS?\b|7\.94OZ|19\.2OZ|24OZ") & ~has(r"CANADA|CANADIAN"))
mix = strong & ~can & (has(r"MARGARITA|\bMARG\b|LONG ISLAND|PINA COLADA|MOJITO|EGG ?NOG|COSMO\b|COCKTAIL|SKINNYGIRL|OLD FASHIONED|MANHATTAN|ON THE ROCKS|MUDSLIDE|DAIQUIRI|WHITE RUSSIAN|NEGRONI|ESPRESSO MARTINI|HORCHATA") & ~has(r"MARGARITAVILLE (GOLD|SILVER)|MANHATTAN RYE"))
d["Drink"] = T.map({"BEER": "Beer", "WINE": "Wine", "LIQUOR": "Spirits", "KEGS": "Kegs", "NON-ALCOHOL": "Soft drinks and ice"}).mask(can | mix, "Ready cocktails")
KINDS = {"LIQUOR": [("Liqueur", r"TRIPLE SEC|LIQUEUR|LIQ\b|CORDIAL|APEROL|CAMPARI|COINTREAU|GRAND MARNIER|BAILEY|IRISH CREAM|KAHLUA|LIMONCELLO|LIMONI|AMARETTO|DISARONNO|DEKUYPER|SCHNAPP|SAMBUCA|AMARO|FERNET|CURACAO|JAGERMEISTER|FIREBALL|SOUTHERN COMFORT|CHARTREUSE|MIDORI|LICOR 43|LICOR|PATRON (CITRONGE|XO)|GODIVA|CREME DE|ROMANA|ST\.? GERMAIN|DRAMBUIE|FRANGELICO|CAFFE|IRISH MIST|PIMM|B&B|GOLDSCHLAGER|RUMCHATA|ALIZE|X RATED|TIA MARIA|CHAMBORD|HPNOTIQ"),
         ("Tequila and mezcal", r"TEQ|MEZCAL|JOSE CUERVO|\b1800\b|SAUZA|HORNITOS|PATRON|DON JULIO|CASAMIGOS|ESPOLON|JIMADOR|HERRADURA|MILAGRO|CAZADORES|CORAZON|DESTILADOR|MONTE ALBAN|CENTENARIO (ANEJO|PLATA|REPO|ROSAN)|\b(REPOSADO|REPO|ANEJO|BLANCO|PLATA)\b(?!.*RUM)|AGAVE|CAMARENA|LUNAZUL|OLMECA|AVION|CLASE AZUL|MONTEZUMA"),
         ("Whiskey", r"WHISK|WHSK|\bWKY\b|WHIS\b|BOURB|\bBRBN\b|SCOTCH|\bRYE\b|JACK DANIEL|JIM BEAM|MAKER|EVAN +WILLIAMS|E WILLIAMS|JOHNNIE|KENTUCKY|WOODFORD|CROWN ROYAL|MONKEY SHOULDER|TULLAMORE|JAMESON|GLEN|MACALLAN|BALVENIE|BUCHANAN|DEWAR|SEAGRAM'?S (7|V)|CHIVAS|LAPHROAIG|OBAN|WILD TURKEY|GENTLEMAN JACK|1792|KNOB|BULLEIT|BUFFALO TRACE|HIGHLAND PARK|BOWMORE|LAGAVULIN|TALISKER|FOUR ROSES|ELIJAH|RUSSELL|WILLETT|J&B|REBEL|CANADIAN|MIST\b|MALT|BUSHMILL|POWERS|PROPER|YAMAZAKI|SUNTORY|HIBIKI|NIKKA|TOKI|BASIL HAYDEN|ANGEL'S ENVY|MICHTER|EAGLE RARE|WELLER|BLANTON|OLD (FORESTER|GRAND|CROW|OVERHOLT|FITZ)|UNCLE NEAREST|FAMOUS GROUSE|CUTTY|CLAN MAC|JOHN BARR|ARDBEG|SINGLE BARREL|KNAPPOGUE|REDBREAST|LARCENY|HEAVEN HILL|HIGH WEST|WHISTLE|TEMPLETON|SAZERAC"),
         ("Vodka", r"VODKA|VOD\b|VDK|TITO|SMIRNOFF|ABSOLUT|GREY GOOSE|KETEL|CIROC|SVEDKA|SKYY|PINNACLE|STOLI|BOWMAN|BELVEDERE|CHOPIN|THREE OLIVES|BURNETT|WHEATLEY"),
         ("Gin", r"\bGIN\b|TANQUERAY|BOMBAY|HENDRICK|BEEFEATER|MONKEY 47|GORDON'?S|AVIATION|BOTANIST|ROKU"),
         ("Rum and cachaca", r"\bRUM\b|RHUM|\bRON\b|BACARDI|CAPTAIN MORGAN|MALIBU|ZACAPA|DIPLOMATICO|BARBANCOURT|CACHACA|WRAY|APPLETON|PYRAT|FLOR DE CANA|GOSLING|MYERS|KRAKEN|SAILOR JERRY|BUMBU|MOUNT GAY|PIRASSUNUNGA"),
         ("Cognac and brandy", r"COGNAC|BRANDY|HENNESSY|REMY|COURVOISIER|MARTELL|RAYNAL|PISCO|D'?USSE|\bVSOP\b|\bVS\b|\bXO\b|ARMAGNAC|CALVADOS|GRAPPA|MASSON|E ?& ?J|CHRISTIAN BROTHERS")],
         "WINE": [("Sparkling", r"PROSECCO|CHAMP|BRUT|SPARK|SPUMANTE|CAVA\b|CREMANT|ASTI\b|MOET|VEUVE"), ("Rose", r"\bROSE\b|WHT ZIN|WHITE ZIN|WH?/ZIN|\bRSE\b|BLUSH"), ("Sauvignon blanc", r"SAUV(IGNON)?\.? ?BL|S/BL|SAUV B"), ("Chardonnay", r"CHARD"), ("Pinot grigio", r"P(INOT)?[ /]*GRI"), ("Pinot noir", r"P(INOT)?[ /]*NOIR|P/N\b"),
         ("Cabernet", r"\bCAB"), ("Merlot", r"MERLOT|\bMER\b|-MER\b"), ("Malbec", r"MALBEC"), ("Riesling", r"RIES"), ("Moscato", r"MOSC"), ("Red blend", r"RED BL|\bBLEND\b"), ("Sangria", r"SANGRIA"), ("Sake", r"SAKE|JUNMAI")],
         "BEER": [("Hard seltzer and tea", r"SELTZER|WHITE CLAW|TRULY|TWISTED TEA|HARD TEA|HARD LEMON|BON (&|AND) VIV|MIKE'?S|SMIRNOFF ICE|\bSPIKED"), ("Cider", r"CIDER|ANGRY ORCHARD"), ("IPA and pale ale", r"\bD?IPA\b|HAZY|PALE ALE|LITTLE THING"), ("Stout and porter", r"STOUT|PORTER|GUINNESS"), ("Lager and other beer", r".")]}
kind = pd.Series("", index=range(len(d)))
d = d.reset_index(drop=True)
n = d.n
for t, ks in KINDS.items():
    for k, r in ks:
        kind = kind.mask(kind.eq("") & d.item_type.eq(t) & n.str.contains(r, regex=True), k)
kind = kind.mask(kind.eq("") & d.item_type.eq("LIQUOR"), "Other spirits").mask(kind.eq("") & d.item_type.eq("WINE"), "Other wine")
kind = kind.mask(d.Drink.eq("Ready cocktails"), "Bottled mixes").mask(can.reset_index(drop=True), "Canned cocktails").mask(d.Drink.eq("Kegs"), "Kegs").mask(d.Drink.eq("Soft drinks and ice"), "Soft drinks and ice")
d["Kind"] = kind
BRAND = ["MODELO", "CORONA", "HEINEKEN", "MILLER LITE", "BUD LIGHT", "BUDWEISER|^BUD ", "COORS", "STELLA", "MICHELOB", "YUENGLING", "GUINNESS", "BLUE MOON", "SAM(UEL)? ADAMS", "SIERRA NEVADA", "NATURAL|NATTY", "MILWAUKEE", "WHITE CLAW", "TRULY", "TWISTED TEA", "FLYING DOG", "DOGFISH", "PACIFICO", "PABST", "NEW BELGIUM",
         "SURFSIDE", "HIGH NOON", "CUTWATER", "BUZZBALL", "SUPER LYTE", "TITO", "SMIRNOFF", "SVEDKA", "ABSOLUT", "GREY GOOSE", "KETEL", "BOWMAN", "PINNACLE", "ARISTOCRAT", "BACARDI", "CAPTAIN MORGAN", "JACK DANIEL", "JIM BEAM", "MAKER", "JOHNNIE WALKER", "JAMESON", "HENNESSY", "PATRON", "DON JULIO", "CASAMIGOS", "ESPOLON", "JOSE CUERVO", "TANQUERAY",
         "BAREFOOT", "WOODBRIDGE", "SUTTER HOME", "BLACK BOX", "YELLOW TAIL", "LA MARCA", "APOTHIC", "K(ENDALL)? JACKSON", "KIM CRAWFORD", "FRONTERA", "BOTA BOX", "FRANZIA", "MEIOMI", "CAVIT", "BOGLE", "JOSH", "FLIPFLOP"]
SHOW = {"BUDWEISER|^BUD ": "Budweiser", "SAM(UEL)? ADAMS": "Samuel Adams", "NATURAL|NATTY": "Natural", "BUZZBALL": "BuzzBallz", "TITO": "Tito's", "JACK DANIEL": "Jack Daniel's", "MAKER": "Maker's Mark", "K(ENDALL)? JACKSON": "Kendall-Jackson", "KETEL": "Ketel One", "BOWMAN": "Bowman's", "MILWAUKEE": "Milwaukee's Best", "STELLA": "Stella Artois", "MICHELOB": "Michelob", "DON JULIO": "Don Julio"}
brand = pd.Series("", index=d.index)
for b in BRAND:
    brand = brand.mask(brand.eq("") & n.str.contains("(?:" + b.replace("(", "(?:") + ")", regex=True), SHOW.get(b, b.title()))
d["Brand"] = brand.replace("", "Other brands")
sz = n.str.extract(r"(\d*\.?\d+) ?(ML|LITER|LTR|L)\b")
ml = pd.to_numeric(sz[0]) * sz[1].map({"ML": 1}).fillna(1000)
ml = ml.where(ml >= 20, ml * 1000)                                     # 1.75ML is a slip for 1.75L
d["Bottle"] = pd.cut(ml, [0, 60, 225, 400, 720, 780, 1100, 1800, 99999], labels=["1 Mini, 50 ml", "2 Pocket, 100 to 200 ml", "3 Half, 375 ml", "4 About 500 to 700 ml", "5 Standard, 750 ml", "6 One litre", "7 Big, 1.5 to 1.75 litres", "8 Boxes and bigger"]).astype(object).fillna("Not given")
MON = "01 Jan,02 Feb,03 Mar,04 Apr,05 May,06 Jun,07 Jul,08 Aug,09 Sep,10 Oct,11 Nov,12 Dec".split(",")
d["Year_no"], d["Month_name"] = d.calendar_year, d.cal_month_num.map(lambda m: MON[m - 1])
d["Month_label"] = d.Year_no.astype(str) + " " + d.Month_name
key = ["Year_no", "Month_name", "Month_label", "Drink", "Kind", "Brand", "Bottle"]
long = pd.concat([d[key + ["n"]].assign(Channel=c, Cases_n=d[v]) for c, v in (("County stores", "rtl_sales"), ("Restaurants and shops", "whs_sales"))])
long = long[long.Cases_n.fillna(0).ne(0)]
same = long.Year_no.isin([2017, 2019, 2026]) & long.Month_name.isin(["06 Jun", "07 Jul", "08 Aug", "09 Sep", "11 Nov"])
long["Compare"] = (long.Year_no.astype(str) + ", five months").where(same, "(other months)")
sales = long.groupby(key + ["Channel", "Compare"], as_index=False).Cases_n.sum().assign(Part="Sales")
five = long[same]
p = five.groupby(["n", "Drink", "Kind", "Brand"]).apply(lambda g: pd.Series({"c19": g[g.Year_no.eq(2019)].Cases_n.sum(), "c26": g[g.Year_no.eq(2026)].Cases_n.sum()}), include_groups=False).reset_index()
p = p[p[["c19", "c26"]].max(axis=1).ge(20)]
prod = pd.DataFrame({"Part": "Product", "Product": p.n.str.title().str.replace("'S", "'s"), "Drink": p.Drink, "Kind": p.Kind, "Brand": p.Brand, "Cases_2019": p.c19.round(1), "Cases_2026": p.c26.round(1)})
FONT = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "6": "111100111101111", "7": "111001001010010", "9": "111101111001111"}
dots, ORDER = [], ["Spirits", "Wine", "Beer", "Ready cocktails", "Soft drinks and ice"]
for i, y in enumerate((2017, 2019, 2026)):                             # three glasses: a dot is 500 cases sold in the county's own stores
    x0, s = i * 40, five[five.Year_no.eq(y) & five.Channel.eq("County stores")].groupby("Drink").Cases_n.sum()
    liquid = [k for k in ORDER for _ in range(round(s.get(k, 0) / 500))]
    print(y, s.round().to_dict(), len(liquid))
    row = 0
    while liquid:
        w = 24 + row // 4                                              # the glass gets wider to the top
        w += w % 2
        for q in range(min(w, len(liquid))):
            dots.append((x0 + q - (w - 1) / 2, row, liquid.pop(0), str(y)))
        row += 1
    for r in range(-1, 41):
        w = 24 + max(r, 0) // 4
        w += w % 2
        for e in (-(w + 1) / 2 - .3, (w + 1) / 2 + .3):
            dots.append((x0 + e, r, "The glass", str(y)))
    dots += [(x0 + q - 11.5, -1.6, "The glass", str(y)) for q in range(24)]
    for j, c in enumerate(str(y)):
        dots += [(x0 + (j - 1.5) * 5 + (q % 3) - 1, -5 - (q // 3), "The glass", str(y)) for q in range(15) if FONT[c][q] == "1"]
g = pd.DataFrame(dots, columns=["Dot_x", "Dot_y", "Drink", "yy"])
g["Part"], g["Dot"] = "Glass", ["Dot " + str(i) for i in range(len(g))]
t = pd.concat([sales, prod, g.drop(columns="yy")])
for c in ("Month_name", "Month_label", "Drink", "Kind", "Brand", "Bottle", "Channel", "Compare", "Product", "Dot"):
    t[c] = t[c].fillna("(all)")
t["Year_no"], t["Cases_n"] = t.Year_no.astype("Int64"), t.Cases_n.round(3)
t.to_csv(CLEAN / "cocktails.csv", index=False)
if __name__ == "__main__":
    print(len(t), t.Part.value_counts().to_dict())
    pd.set_option("display.width", 250, "display.max_rows", 400)
    show = lambda i, q=five: print(q.pivot_table(index=i, columns="Year_no", values="Cases_n", aggfunc="sum").round().sort_values(2026, ascending=False).head(60).to_string())
    show("Drink"), show(["Drink", "Kind"]), show("Brand"), show(["Channel", "Drink"]), show("Bottle", five[five.Drink.eq("Spirits")])
    o = long[long.Kind.isin(["Other spirits", "Other wine", "Bottled mixes", "Canned cocktails"])].groupby(["Kind", "n"]).Cases_n.sum()
    for k in ("Other spirits", "Bottled mixes", "Canned cocktails", "Other wine"):
        print(k, "; ".join(f"{a}:{b:.0f}" for a, b in o[k].nlargest(45).items()))
    print(sales[sales.Channel.eq("County stores")].pivot_table(index="Month_label", columns="Drink", values="Cases_n", aggfunc="sum").round().to_string())
