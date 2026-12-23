"""Round 16: clean the raw downloads into one flat CSV for each report. python prep.py RAW_DIR OUT_DIR netflix|breaches|chess|heritage|fuel"""
import json
import re
import sys
import warnings
import zipfile
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore")
RAW, OUT, WHAT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
OUT.mkdir(parents=True, exist_ok=True)


def save(d, name):
    d.to_csv(OUT / name, index=False, encoding="utf-8")
    print(name, d.shape, d.columns.tolist())


def bands(s, edges, labels):
    """Numbered text bands (they sort by the number); a missing value stays its own band."""
    r = pd.cut(s, edges, right=False, labels=labels).astype(object)
    return r.where(s.notna(), "9 Unknown")


NETFLIX_REGIONS = {
    "Europe": "AT BE BG HR CY CZ DK EE FI FR DE GR HU IS IE IT LV LT LU MT NL NO PL PT RO RU RS SK SI ES SE CH TR UA GB",
    "Latin America and the Caribbean": "AR BS BO BR CL CO CR DO EC SV GP GT HN JM MQ MX NI PA PY PE TT UY VE GF",
    "North America": "US CA", "Asia": "BD HK IN ID JP MY MV PK PH SG KR LK TW TH VN",
    "Middle East and Africa": "BH EG IL JO KW LB MA NG OM QA SA ZA AE KE MU RE", "Oceania": "AU NZ NC"}


def netflix():
    c = pd.read_csv(RAW / "netflix_countries.tsv", sep="\t", keep_default_na=False, na_values=[""])
    g = pd.read_csv(RAW / "netflix_global.tsv", sep="\t")
    reg = {i: r for r, v in NETFLIX_REGIONS.items() for i in v.split()}
    miss = sorted(set(c.country_iso2) - set(reg))
    assert not miss, miss
    c["Region"], c["Scope"], c["Language"] = c.country_iso2.map(reg), "Country lists", "Not stated in country lists"
    g["country_name"], g["Region"], g["Scope"] = "World (global list)", "World (global list)", "Global list"
    g["Language"] = g.category.map(lambda x: "Not in English" if "Non-English" in x else "In English")
    g["category"] = g.category.str.split(" ").str[0]
    d = pd.concat([c, g], ignore_index=True)
    reach = c.groupby("show_title").country_name.nunique()
    d["Reach"] = d.show_title.map(reach)
    d["Reach_band"] = bands(d.Reach, [1, 2, 6, 21, 61, 200], ["1 One country", "2 2 to 5 countries", "3 6 to 20 countries", "4 21 to 60 countries", "5 61 to 94 countries"])
    d["season_title"] = [s if isinstance(s, str) else t for s, t in zip(d.season_title, d.show_title)]
    d["runtime"] = d.runtime.round(2)
    d = d.rename(columns={"week": "Date", "country_name": "Country", "category": "Kind", "show_title": "Title", "season_title": "Season", "weekly_rank": "Rank", "weekly_hours_viewed": "Hours",
                          "weekly_views": "Views_count", "cumulative_weeks_in_top_10": "Weeks_so_far", "runtime": "Runtime_hours"})
    for k in ("Hours", "Views_count"):
        d[k] = d[k].astype("Int64")
    d["Kind"] = d.Kind.replace({"Films": "Films", "TV": "Series"})
    save(d.sort_values(["Title", "Season", "Date", "Country"])[["Date", "Scope", "Country", "Region", "Kind", "Language", "Title", "Season", "Rank", "Weeks_so_far", "Reach_band", "Reach", "Hours", "Views_count"]], "netflix.csv")


CLASS_GROUPS = [
    ("Passwords and keys", r"password|security question|auth token|\bpin|encrypted key|mnemonic|login histor"),
    ("Money", r"credit card|bank|purchase|payment|income|account balance|credit s|net worth|financial|loan|taxation|donation|wallet|cvv|earnings|buying|booking|utility bill|reward|loyalty|warranty|order|shipment|delivery|socioeconomic|living cost"),
    ("Identity documents", r"government issued|passport number|social security|driver|national id|vehicle|licence plate"),
    ("Private life", r"sexual|relig|ethnic|race|health|hiv|disab|drinking|smoking|drug|marital|relationship|family|parent|spouse|political|messages|chat|physical attribute|habit|personal|interest|caste|biometric|beauty|fetish|tattoo|fitness|mothers|astrolog|social connection|address book|appointments|photo|audio|deceased"),
    ("Contact details", r"email|phone|physical address|instant messenger|social media|website url|homepage"),
    ("Who you are", r"name|birth|gender|age|national|citizen|salutation|language|avatar|bio|place"),
    ("Place and device", r"ip address|geographic|latitude|device|browser|user agent|time zone|imei|imsi|mac address|telecom|cellular|apps installed|travel|flights"),
    ("Work and school", r"job|employ|education|occupation|academic|career|professional|school|work|survey|company"),
]


def breaches():
    b = pd.DataFrame(json.load(open(RAW / "breaches.json", encoding="utf-8")))
    n0 = len(b)
    b = b[~b.IsFabricated].copy()
    b["Breach_date"], b["Added"] = pd.to_datetime(b.BreachDate), pd.to_datetime(b.AddedDate).dt.tz_localize(None).dt.normalize()
    b = b.sort_values("Added").reset_index(drop=True)
    b["Breach_id"] = b.index + 1
    withheld = b.IsSensitive.cumsum()
    b["Breach"] = [f"Name withheld, sensitive site {k:02d}" if s else t for s, t, k in zip(b.IsSensitive, b.Title, withheld)]
    b["Source_kind"] = ["Spam list" if s else "Malware or stealer log" if (m or st) else "Collection with no single site" if not dom else "Website or app"
                        for s, m, st, dom in zip(b.IsSpamList, b.IsMalware, b.IsStealerLog, b.Domain)]
    b["Size_band"] = bands(b.PwnCount, [0, 1e5, 1e6, 1e7, 1e8, 1e11], ["1 Under 100 thousand", "2 100 thousand to 1 million", "3 1 to 10 million", "4 10 to 100 million", "5 Over 100 million"])
    b["Delay_days"] = (b.Added - b.Breach_date).dt.days
    b["Delay_band"] = bands(b.Delay_days, [0, 8, 31, 91, 366, 1096, 1e5], ["1 Within a week", "2 8 to 30 days", "3 1 to 3 months", "4 3 months to a year", "5 1 to 3 years", "6 Over 3 years"])
    b["Passwords_leaked"] = ["Yes" if "Passwords" in x else "No" for x in b.DataClasses]
    b["Added_year"] = b.Added.dt.year
    d = b.explode("DataClasses").rename(columns={"DataClasses": "Data_class", "PwnCount": "Accounts_count"})
    d["Class_group"] = [next((g for g, rx in CLASS_GROUPS if re.search(rx, x.lower())), "Other") for x in d.Data_class]
    print(n0, "->", len(b), "withheld", int(b.IsSensitive.sum()), d.Class_group.value_counts().to_dict(), d[d.Class_group == "Other"].Data_class.unique()[:40])
    d["Breach_date"], d["Added"] = d.Breach_date.dt.strftime("%Y-%m-%d"), d.Added.dt.strftime("%Y-%m-%d")
    save(d[["Breach_date", "Added", "Added_year", "Breach_id", "Breach", "Source_kind", "Accounts_count", "Size_band", "Data_class", "Class_group", "Passwords_leaked", "Delay_days", "Delay_band"]], "breaches.csv")


FEDS = """Europe: ALB Albania|AND Andorra|ARM Armenia|AUT Austria|AZE Azerbaijan|BEL Belgium|BIH Bosnia and Herzegovina|BLR Belarus|BUL Bulgaria|CRO Croatia|CYP Cyprus|CZE Czechia|DEN Denmark|ENG England|ESP Spain|EST Estonia|FAI Faroe Islands|FIN Finland|FRA France|GCI Guernsey|GEO Georgia|GER Germany|GRE Greece|HUN Hungary|IOM Isle of Man|IRL Ireland|ISL Iceland|ISR Israel|ITA Italy|JCI Jersey|KOS Kosovo|LAT Latvia|LIE Liechtenstein|LTU Lithuania|LUX Luxembourg|MDA Moldova|MKD North Macedonia|MLT Malta|MNC Monaco|MNE Montenegro|NED Netherlands|NOR Norway|POL Poland|POR Portugal|ROU Romania|RUS Russia|SCO Scotland|SLO Slovenia|SMR San Marino|SRB Serbia|SUI Switzerland|SVK Slovakia|SWE Sweden|TUR Turkiye|UKR Ukraine|WLS Wales|GIB Gibraltar|GRL Greenland
Asia: AFG Afghanistan|BAN Bangladesh|BHU Bhutan|BRN Bahrain|BRU Brunei|CAM Cambodia|CHN China|HKG Hong Kong|INA Indonesia|IND India|IRI Iran|IRQ Iraq|JOR Jordan|JPN Japan|KAZ Kazakhstan|KGZ Kyrgyzstan|KOR South Korea|KSA Saudi Arabia|KUW Kuwait|LAO Laos|LBN Lebanon|LIB Lebanon|MAC Macau|MAS Malaysia|MDV Maldives|MGL Mongolia|MYA Myanmar|NEP Nepal|OMA Oman|PAK Pakistan|PHI Philippines|PLE Palestine|QAT Qatar|SGP Singapore|SRI Sri Lanka|SYR Syria|THA Thailand|TJK Tajikistan|TKM Turkmenistan|TLS Timor-Leste|TPE Chinese Taipei|UAE United Arab Emirates|UZB Uzbekistan|VIE Vietnam|YEM Yemen
Americas: AHO Netherlands Antilles|ANT Antigua and Barbuda|ARG Argentina|ARU Aruba|BAH Bahamas|BAR Barbados|BER Bermuda|BIZ Belize|BOL Bolivia|BRA Brazil|CAN Canada|CAY Cayman Islands|CHI Chile|COL Colombia|CRC Costa Rica|CUB Cuba|DMA Dominica|DOM Dominican Republic|ECU Ecuador|ESA El Salvador|GRN Grenada|GUA Guatemala|GUY Guyana|HAI Haiti|HON Honduras|ISV US Virgin Islands|IVB British Virgin Islands|JAM Jamaica|LCA Saint Lucia|MEX Mexico|NCA Nicaragua|PAN Panama|PAR Paraguay|PER Peru|PUR Puerto Rico|SKN Saint Kitts and Nevis|SUR Suriname|TTO Trinidad and Tobago|URU Uruguay|USA United States|VEN Venezuela|VIN Saint Vincent and the Grenadines|CUR Curacao
Africa: ALG Algeria|ANG Angola|BDI Burundi|BEN Benin|BOT Botswana|BUR Burkina Faso|CAF Central African Republic|CGO Republic of the Congo|CHA Chad|CIV Ivory Coast|CMR Cameroon|COD DR Congo|COM Comoros|CPV Cape Verde|DJI Djibouti|EGY Egypt|ERI Eritrea|ETH Ethiopia|GAB Gabon|GAM Gambia|GBS Guinea-Bissau|GEQ Equatorial Guinea|GHA Ghana|GUI Guinea|KEN Kenya|LBA Libya|LBR Liberia|LES Lesotho|MAD Madagascar|MAR Morocco|MAW Malawi|MLI Mali|MOZ Mozambique|MRI Mauritius|MTN Mauritania|NAM Namibia|NGR Nigeria|NIG Niger|RSA South Africa|RWA Rwanda|SEN Senegal|SEY Seychelles|SLE Sierra Leone|SOM Somalia|SSD South Sudan|STP Sao Tome and Principe|SUD Sudan|SWZ Eswatini|TAN Tanzania|TOG Togo|TUN Tunisia|UGA Uganda|ZAM Zambia|ZIM Zimbabwe
Oceania: KIR Kiribati|AUS Australia|FIJ Fiji|GUM Guam|MHL Marshall Islands|NCL New Caledonia|NRU Nauru|NZL New Zealand|PLW Palau|PNG Papua New Guinea|SAM Samoa|SOL Solomon Islands|TGA Tonga|VAN Vanuatu
Other: FID Under the FIDE flag|NON No federation"""


def chess():
    z = zipfile.ZipFile(RAW / "fide.zip")
    raw = z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]
    d = pd.DataFrame([(x[15:76].strip(), x[76:80].strip(), x[80:84].strip(), x[84:89].strip(), x[89:94].strip(), x[113:119].strip(), x[126:132].strip(), x[132:].strip()) for x in raw],
                     columns=["Player", "Fed", "Sex", "tit", "wtit", "Rating", "by", "flag"])
    fed = {x.split(" ", 1)[0]: (x.split(" ", 1)[1], line.split(": ")[0]) for line in FEDS.splitlines() for x in line.split(": ", 1)[1].split("|")}
    print("unknown federations", {k: int(v) for k, v in d[~d.Fed.isin(fed)].Fed.value_counts().items()})
    d["Federation"], d["Continent"] = d.Fed.map(lambda x: fed.get(x, (x, "Other"))[0]), d.Fed.map(lambda x: fed.get(x, (x, "Other"))[1])
    d["Rating"], d["by"] = d.Rating.astype(int), pd.to_numeric(d.by, errors="coerce")
    d["Age"] = (2026 - d.by).where(d.by.between(1920, 2022))
    d["Sex"] = d.Sex.map({"M": "Men and boys", "F": "Women and girls"})
    d["Status"] = d.flag.map(lambda x: "Inactive" if "i" in x else "Active")
    names = {"GM": "1 Grandmaster (GM)", "IM": "2 International master (IM)", "FM": "3 FIDE master (FM)", "CM": "4 Candidate master (CM)", "WGM": "5 Woman grandmaster (WGM)", "WIM": "6 Woman international master (WIM)",
             "WFM": "7 Woman FIDE master (WFM)", "WCM": "8 Woman candidate master (WCM)"}
    d["Title_held"] = d.tit.where(d.tit != "", d.wtit).map(names).fillna("9 No title")
    d["Age_band"] = bands(d.Age, [0, 10, 15, 20, 30, 40, 50, 60, 70, 120], ["01 Under 10", "02 10 to 14", "03 15 to 19", "04 20 to 29", "05 30 to 39", "06 40 to 49", "07 50 to 59", "08 60 to 69", "10 70 and over"]).replace({"9 Unknown": "11 Unknown", "10 70 and over": "09 70 and over"})
    d["Rating_band"] = (d.Rating // 100 * 100).astype(str)
    named = d.tit.eq("GM") | d.wtit.eq("WGM") | d.Rating.ge(2500)
    print("named", int(named.sum()), "players", len(d), "women", int(d.Sex.str.startswith("W").sum()), "no birth year", int(d.Age.isna().sum()))
    keys = ["Federation", "Continent", "Sex", "Status", "Title_held", "Age", "Age_band", "Rating_band"]
    a = d[named].assign(Players_count=1, Rating_sum=d.Rating)[["Player", "Rating"] + keys + ["Players_count", "Rating_sum"]]
    r = d[~named].groupby(keys, dropna=False).agg(Players_count=("Rating", "size"), Rating_sum=("Rating", "sum")).reset_index()
    r["Player"], r["Rating"] = "Not named in this report", pd.NA
    out = pd.concat([a, r], ignore_index=True)
    out["Age"], out["Rating"] = out.Age.astype("Int64"), out.Rating.astype("Int64")
    assert out.Players_count.sum() == len(d) and out.Rating_sum.sum() == d.Rating.sum()
    save(out.sort_values(["Rating_sum"], ascending=False).sort_values(keys[:4] + ["Age"], kind="stable")[["Player", "Rating"] + keys + ["Players_count", "Rating_sum"]], "chess.csv")


CRITERIA = ["01 (i) A masterpiece of human genius", "02 (ii) An exchange of human values", "03 (iii) A testimony to a civilisation", "04 (iv) A type of building or landscape", "05 (v) A traditional settlement or land use",
            "06 (vi) Tied to events, ideas or beliefs", "07 (vii) Exceptional natural beauty", "08 (viii) Stages of the Earth's history", "09 (ix) Ecological processes", "10 (x) Habitats and threatened species"]
SHORT = {"United Kingdom of Great Britain and Northern Ireland": "United Kingdom", "Iran (Islamic Republic of)": "Iran", "United States of America": "United States", "Netherlands (Kingdom of the)": "Netherlands",
         "Bolivia (Plurinational State of)": "Bolivia", "United Republic of Tanzania": "Tanzania", "Democratic Republic of the Congo": "DR Congo", "Lao People's Democratic Republic": "Laos",
         "Democratic People's Republic of Korea": "North Korea", "Republic of Korea": "South Korea", "Venezuela (Bolivarian Republic of)": "Venezuela", "Russian Federation": "Russia", "Syrian Arab Republic": "Syria", "Viet Nam": "Vietnam",
         "Micronesia (Federated States of)": "Micronesia", "Republic of Moldova": "Moldova", "Brunei Darussalam": "Brunei"}


def heritage():
    u = pd.read_excel(RAW / "unesco.xlsx")
    u["Site"] = u.name_en.str.replace(r"<br\s*/?>", ": ", regex=True).str.replace(r"<[^>]+>", "", regex=True).str.replace(r"\s+", " ", regex=True).str.replace(" : ", ": ").str.strip()
    u["Country"] = u.states_name_en.str.split(",").map(lambda v: [SHORT.get(x.strip(), x.strip()) for x in v])
    one = u[u.Country.map(len) == 1]
    region = {c[0]: r for c, r in zip(one.Country, one.region_en) if "," not in r}
    flags = ["C1", "C2", "C3", "C4", "C5", "C6", "N7", "N8", "N9", "N10"]
    u["Criterion"] = [[CRITERIA[i] for i, f in enumerate(flags) if r[f] == 1] or ["11 None stated"] for _, r in u[flags].iterrows()]
    dl = u.danger_list.fillna("").astype(str)
    u["Danger"] = ["In danger now" if d == 1 else "Was in danger" if x else "Never on the danger list" for d, x in zip(u.danger, dl)]
    print("danger check", u.Danger.value_counts().to_dict(), dl[(u.danger == 1)].str[:1].value_counts().to_dict())
    u["Danger_since"] = [int(m.group()) if d == 1 and (m := re.search(r"\d{4}", x[::1].split(";")[-1].split(",")[-1])) else pd.NA for d, x in zip(u.danger, dl)]
    u["Shared"] = u.Country.map(lambda c: "Shared by several countries" if len(c) > 1 else "In one country")
    u["Area_km2"] = (u.area_hectares / 100).round(3)
    u["Decade"] = (u.date_inscribed // 10 * 10).astype(str) + "s"
    u["Date"] = u.date_inscribed.astype(str) + "-01-01"
    d = u.explode("Country").explode("Criterion")
    d["Region"] = [region.get(c) or r.split(",")[0] for c, r in zip(d.Country, d.region_en)]
    d = d.rename(columns={"id_no": "Site_no", "category": "Kind", "latitude": "Lat", "longitude": "Lon"})
    d["Lat"], d["Lon"], d["Danger_since"] = d.Lat.round(3), d.Lon.round(3), d.Danger_since.astype("Int64")
    print("sites", d.Site_no.nunique(), len(u), "names", u.Site.nunique(), "countries", d.Country.nunique(), "no place", int(u.longitude.isna().sum()), u[u.Site.duplicated(keep=False)].Site.tolist()[:6])
    save(d[["Date", "Site_no", "Site", "Country", "Region", "Kind", "Criterion", "Decade", "Danger", "Danger_since", "Shared", "Area_km2", "Lat", "Lon"]], "heritage.csv")


CC = dict(x.split("=") for x in "EU=EU average|EUR=Euro area average|AT=Austria|BE=Belgium|BG=Bulgaria|CY=Cyprus|CZ=Czechia|DE=Germany|DK=Denmark|EE=Estonia|ES=Spain|FI=Finland|FR=France|GR=Greece|HR=Croatia|HU=Hungary|IE=Ireland|IT=Italy|LT=Lithuania|LU=Luxembourg|LV=Latvia|MT=Malta|NL=Netherlands|PL=Poland|PT=Portugal|RO=Romania|SE=Sweden|SI=Slovenia|SK=Slovakia|UK=United Kingdom".split("|"))
FUELS = {"euro95": "Petrol 95", "diesel": "Diesel", "LPG": "LPG (autogas)", "heating_oil": "Heating oil"}


def fuel():
    parts = []
    for sheet, col in (("Prices with taxes", "with_tax"), ("Prices wo taxes", "wo_tax")):
        o = pd.read_excel(RAW / "oil.xlsx", sheet_name=sheet, header=None)
        dates = pd.to_datetime(o[0], errors="coerce", format="%Y-%m-%d %H:%M:%S")
        rows = dates.notna()
        for j, name in enumerate(o.iloc[0]):
            m = re.fullmatch(r"([A-Z]+)_price_(with|wo)_tax_(\w+)", str(name))
            if m and m.group(3) in FUELS:
                v = pd.to_numeric(o.loc[rows, j].astype(str).str.replace(",", ""), errors="coerce") / 1000
                parts.append(pd.DataFrame({"Date": dates[rows], "Country": CC[m.group(1)], "Fuel": FUELS[m.group(3)], "k": col, "v": v}))
    d = pd.concat(parts).dropna(subset=["v"])
    print("duplicates", int(d.duplicated(["Date", "Country", "Fuel", "k"]).sum()), "zero", int((d.v <= 0).sum()))
    d = d[d.v > 0].drop_duplicates(["Date", "Country", "Fuel", "k"]).pivot(index=["Date", "Country", "Fuel"], columns="k", values="v").reset_index()
    d = d.rename(columns={"with_tax": "Pump_price", "wo_tax": "Net_price"})
    print(d.groupby("Fuel")[["Pump_price", "Net_price"]].describe().T.to_string())
    bad = d[(d.Pump_price < d.Net_price)]
    print("pump below net", len(bad), bad.groupby(["Country", "Fuel"]).size().nlargest(8).to_dict())
    d["Group"] = d.Country.map(lambda c: "Average of a group" if "average" in c else "Former member" if c == "United Kingdom" else "EU member")
    d["Tax_amount"] = d.Pump_price - d.Net_price
    for k in ("Pump_price", "Net_price", "Tax_amount"):
        d[k] = d[k].round(4)
    d["Date"] = d.Date.dt.strftime("%Y-%m-%d")
    save(d.sort_values(["Country", "Fuel", "Date"])[["Date", "Country", "Group", "Fuel", "Pump_price", "Net_price", "Tax_amount"]], "fuel.csv")


{"netflix": netflix, "breaches": breaches, "chess": chess, "heritage": heritage, "fuel": fuel}[WHAT]()
