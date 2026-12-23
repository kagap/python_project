"""Round 19: the languages of the world (Glottolog)."""
import pandas as pd
from pages1 import ch
from pages2 import LATLON, heat, rank, wmap

FAM = {"Atlantic-Congo": "#E0365E", "Austronesian": "#1C7ED6", "Indo-European": "#2F9E44", "Sino-Tibetan": "#F08C00", "Afro-Asiatic": "#7B3FE4", "Nuclear Trans New Guinea": "#0CA5A5", "Pama-Nyungan": "#D6409F", "Otomanguean": "#8A5A2B", "Austroasiatic": "#D6A700", "Isolate": "#241A3D", "Another family": "#A9AEC0"}
AREA = {"Africa": "#E0365E", "Papunesia": "#1C7ED6", "Eurasia": "#2F9E44", "North America": "#F08C00", "South America": "#7B3FE4", "Australia": "#0CA5A5"}
KIND = {"Sign language": "#E0365E", "Unclassified": "#8D93A6", "Pidgin": "#F08C00", "Artificial language": "#7B3FE4", "Speech register": "#0CA5A5", "Mixed language": "#2F9E44"}
N = "Languages"


def cycle(names, palette):
    """A colour for every bar, the palette over and over."""
    return {n: palette[i % len(palette)] for i, n in enumerate(names)}


def pages(clean):
    d = pd.read_csv(clean / "languages.csv", keep_default_na=False)
    bands = ["Lat_band", sorted(b for b in d.Lat_band.unique() if b != "Not known")]
    spoken = ["Kind", ["Spoken language"]]
    real = ["Family", [f for f in d[d.Kind == "Spoken language"].groupby("Family").Id.nunique().nlargest(40).index if f != "Isolate"]]
    area = ["Area", list(AREA)]
    every = [c for c in d.groupby("Country").Id.nunique().sort_values(ascending=False).index if c != "Not stated"]
    land = ["Country", list(d[d.Country != "Not stated"].groupby("Country").Id.nunique().nlargest(14).index)]
    fams = ["Family_colour", [f for f in FAM if f not in ("Isolate", "Another family")]]
    return [
        dict(key="overview", tab="Map", kpi=[N, "Families", "Languages without relatives", "Sign languages", "Countries"], rows=[
            [1, [[2.4, wmap("Where the languages live: the colour is the family, a dot for each square of one degree", "Family_colour", FAM)], [1, ch("clusteredBarChart", "Family_colour", N, "The nine biggest families, and the rest", colors=["Family_colour", FAM], units=1, filter=spoken)]]]]),
        dict(key="families", tab="Families", rows=[
            [1, [[1.15, dict(kind="treemap", cat="Family", m=N, title="Families by the number of their languages", filter=None)], [1, rank(["Family"], [N, "Countries", "Dialects"], N, "The 40 biggest families", filter=real)]]],
            [0.8, [[1, ch("clusteredColumnChart", "Size_band", N, "Languages by the size of their family", units=1, colors=["Size_band", dict(zip(sorted(d.Size_band.unique()), ["#E0365E", "#F08C00", "#D6A700", "#2F9E44", "#1C7ED6", "#7B3FE4", "#8D93A6"]))])],
                   [1, ch("clusteredBarChart", "Area", "Families", "Families by part of the world", units=1, filter=area, colors=["Area", AREA])]]]]),
        dict(key="countries", tab="Countries", rows=[
            [1, [[1, ch("clusteredBarChart", "Country", N, "Languages by country", units=1, filter=["Country", every], colors=["Country", cycle(every[:60], list(AREA.values()))])],
                 [1.7, heat("Country", "Family_colour", N, "Which families live in the 14 countries with the most languages", [13, 9], filter=land, also=fams, size=9, first=120)]]]]),
        dict(key="tropics", tab="Tropics", title="The warmer, the more languages", rows=[
            [1, [[1.7, ch("columnChart", "Lat_band", N, "Languages by latitude, from south to north: most live between the tropics", series="Area", filter=bands, also=area, colors=["Area", AREA], units=1)],
                 [1, ch("clusteredBarChart", "Area", N, "Languages by part of the world", units=1, filter=area, colors=["Area", AREA])]]],
            [0.8, [[1, heat("Area", "Lat_band", N, "Part of the world by latitude", [5, 11], filter=area, also=bands, size=9, first=110)]]]]),
        dict(key="voices", tab="Rare voices", rows=[
            [1, [[1, rank(["Language", "Area"], ["Dialects in the list"], "Dialects in the list", "Languages with no known relative", filter=["Family", ["Isolate"]])],
                 [1, [ch("clusteredBarChart", "Kind", N, "Not a usual spoken language", units=1, filter=["Kind", list(KIND)], colors=["Kind", KIND]), rank(["Language"], ["Countries it lives in"], "Countries it lives in", "Spoken in the most countries")]],
                 [1, rank(["Language", "Family"], ["Dialects in the list"], "Dialects in the list", "The most dialects in Glottolog")]]]]),
    ]


ID = "DISTINCTCOUNT({T}[Id])"
P = {"WorldLanguages": dict(csv="languages.csv", pages=pages, title="8,243 languages of the world", style="babel", rows="Language and country rows", dims="Family,Area,Kind,Country,Size_band,Family_colour,Lat_band,Dialect_band,Language",
    about="All languages of Glottolog 5.4, a catalogue kept by linguists: 8,243 languages, of which 7,685 are spoken languages of the usual kind. The catalogue counts every language that is known well enough to be told apart, extinct ones too, so this is not the number of languages spoken today, and it does not say how many people speak them. Where a language ends and a dialect begins is a judgement, and other catalogues count differently. A family is the largest group whose common origin Glottolog accepts; a language without relatives is a family of one and is shown apart. Sign languages, pidgins, mixed and artificial languages and those that cannot be classified stand outside the families. A dot marks one central point of each language and not its whole area; 162 languages have no point. A language is counted once in every country in which Glottolog places it, so the countries add up to more than the total. Dialects are those listed in the catalogue: well studied languages have more of them. Papunesia is the name Glottolog gives to New Guinea and the islands of South East Asia and the Pacific.",
    source="Hammarström, Harald, Forkel, Robert, Haspelmath, Martin and Bank, Sebastian. 2026. Glottolog 5.4. Leipzig: Max Planck Institute for Evolutionary Anthropology, https://doi.org/10.5281/zenodo.18840935, licence CC BY 4.0, retrieved on 23 December 2026. Country names: GBIF list of countries. Prepared: one row for each language and country, families coloured, bands added.",
    m=[f"Languages={ID}|#,0", 'Families=CALCULATE(DISTINCTCOUNT({T}[Family]), KEEPFILTERS({T}[Kind] = "Spoken language"), KEEPFILTERS({T}[Family] <> "Isolate"))|#,0', f'Languages without relatives=CALCULATE({ID}, KEEPFILTERS({{T}}[Family] = "Isolate"))|#,0', f'Sign languages=CALCULATE({ID}, KEEPFILTERS({{T}}[Kind] = "Sign language"))|#,0',
       'Countries=CALCULATE(DISTINCTCOUNT({T}[Country]), KEEPFILTERS({T}[Country] <> "Not stated"))|0', "Dialects=SUMX(VALUES({T}[Id]), CALCULATE(MAX({T}[Dialects_count])))|#,0", "Dialects in the list=MAX({T}[Dialects_count])|0", "Countries it lives in=MAX({T}[Countries_count])|0"] + LATLON)}
