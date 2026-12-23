"""Round 17: copy the six projects into the powerbi repo, write the READMEs and commit each project on its own (no push). The about text, source and measures come from gen.py. python place.py CLEAN_DIR BUILD_DIR"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import gen

REPO, SRC = Path("C:/Users/Kamil/Documents/GitHub/powerbi"), Path(sys.argv[2])
NUM = ["fifty-nine", "sixty", "sixty-one", "sixty-two", "sixty-three", "sixty-four", "sixty-five"]
COMMON = "| Details | The underlying rows |\n| About | The data source, the preparation, the measures with their DAX, and how to use the report |"
X = {
    "NycDogs": dict(folder="NycDogs_Licences_2014_2025", pages="seven", look="**a park: the title on a wooden sign and the pages as bones on the lawn**", short="357,677 dogs with a licence in New York City: names, breeds, neighbourhoods and years of birth",
        rows=[("Park", "Five cards, the most popular names, the most common breeds and the dogs by borough"), ("Names", "Names of females and males, **names by borough and the fashions by year of birth**"), ("Breeds", "Breeds with their share of crosses, the fashions by year of birth and by borough"), ("Neighbourhoods", "The 42 neighbourhoods and **which breeds live where**"), ("Ages", "Dogs by year of birth and of the first licence, the share of crossbreeds, and birth years by borough")],
        says="**Bella is the most popular dog name in the city, but among the dogs born in 2020 it is Luna.** Luna went from 0.2% of the dogs born in 2005 to 1.2% of those born in 2020, Max from 1.1% to 0.5%. The Shih Tzu is the most common breed (24,019, crosses included), ahead of the Yorkshire Terrier and the Poodle. Each borough has its own favourite: the Poodle in Manhattan, the Yorkshire Terrier in the Bronx, the Shih Tzu in Brooklyn, Queens and Staten Island. The French Bulldog rose from 0.7% of the dogs born in 2005 to 2.7% in 2020, the Goldendoodle from nothing to 3.7%, and the share of crossbreeds from 10% to 25%."),
    "WildlifeStrikes": dict(folder="WildlifeStrikes_FAA_1990_2026", pages="seven", look="**the sky over an airfield: an aeroplane, a V of birds and the pages as clouds**", short="363,477 collisions of aircraft with birds and other animals reported to the FAA: species, airports, phase and height of the flight, damage and cost",
        rows=[("Overview", "Five cards, strikes by year, by calendar month and time of day, and the animals hit most often"), ("Species", "**How often each species is hit and how often it does damage**, and the most expensive species"), ("Airports", "The airports with the most strikes, and a heat table of airport by calendar month"), ("In flight", "Strikes by phase and height, and the share with damage by height, phase and time of day"), ("Damage", "The most expensive strikes, the share with damage and the reported cost by year")],
        says="**The mourning dove is hit most often, but the Canada goose costs the most.** The dove was hit 19,202 times and did damage in 1.7% of the cases; the goose 2,343 times, with damage in 46% and a reported cost of 268 million dollars. The worst animal to hit is not a bird: 82% of the strikes with a white-tailed deer did damage. The two most expensive strikes were both with Canada geese, an Alaska Airlines A330 in January 2026 (65 million dollars) and the US Airways A320 that landed on the Hudson in January 2009 (54 million). August has the most strikes. Reports grew from 2,121 in 1990 to 24,457 in 2025, while the share with damage fell from 18% to 4%; more reporting of harmless strikes is a likely part of that. 58 people were killed."),
    "WorldWars": dict(folder="WorldWars_UCDP_1989_2025", pages="seven", look="**a staff map: contour lines in the margins and the pages as typed strips pinned to the left edge**", short="4.26 million deaths in organised violence, 1989 to 2025, from the Uppsala Conflict Data Program: a map, countries, conflicts and civilians",
        rows=[("Briefing", "Five cards, deaths by year and kind of violence, by region, and the low, best and high estimate"), ("Map", "**A map of the deaths drawn as dots** of two degrees (no map service)"), ("Countries", "Countries since 1989 and in 2025, and region by decade"), ("Conflicts", "The deadliest conflicts, four wars by year and the number of conflicts by year"), ("Civilians", "Civilians killed by year, region and country, and attacks on civilians without Rwanda in 1994")],
        says="**The 2020s are already deadlier than the whole of the 2010s**: 1.26 million deaths in six years against 0.97 million in ten. 2022 was the worst year since the genocide in Rwanda in 1994, mostly because of Ethiopia (165,000 deaths) and Ukraine (101,000). In 2025 the source counts 245,000 deaths (between 171,000 and 352,000), of them 90,000 in Ukraine and 75,000 in Sudan. At least 37% of all the dead since 1989 were civilians. The number of conflicts with deaths in a year went from 166 in 2010 to 302 in 2025. Only direct deaths are counted, not hunger or disease."),
    "LondonRescues": dict(folder="LondonRescues_LFB_2009_2026", pages="seven", look="**a fire engine from the side: a cat on the ladder, a chequered line and the pages as lockers**", short="the 14,484 call-outs of the London Fire Brigade to help an animal, January 2009 to October 2026: animals, boroughs, hours, costs and the stories",
        rows=[("Station", "Five cards, call-outs by year and animal, who needed help and what kind of rescue"), ("Animals", "Animals by kind of rescue, the average cost, the trend and the place"), ("Boroughs", "**A map of London drawn from the rescues**, a dot for every square kilometre, and the boroughs"), ("Hours", "The day of the week by the hour, the seasons, and the year of the cat, the bird and the fox"), ("Stories", "**The most expensive call-outs in the brigade's own words**, and the exact place")],
        says="**The brigade is called to animals more than twice as often as before the pandemic**: about 600 times a year until 2019, 1,414 times in 2025 and 1,412 times in the first ten months of 2026. More than half of the calls (53%) are for a cat, and the calls for cats went from 269 in 2019 to 871 in 2025. Birds come second and peak in June, cats in July and August. A call-out costs 417 pounds on average, a horse 748. The most expensive was a cat stuck in a wall in Camden in July 2016: 3,912 pounds. Enfield has the most call-outs (651). The costs are notional, hours of an engine at a standard price."),
    "HimalayaClimbs": dict(folder="HimalayaClimbs_1905_2026", pages="seven", look="**the Himalaya before sunrise: snow peaks under stars and the pages as prayer flags on a string**", short="96,979 climbers on 11,956 expeditions in the Nepal Himalaya, 1905 to 2026: peaks, Everest, deaths, nations, women and winter",
        rows=[("Base camp", "Five cards, summits by year and by peak, the share of success and the death rate by decade"), ("Peaks", "**The peaks over 8,000 metres compared**, success against danger, and success by height and season"), ("Everest", "Summits by year and side, deaths by year, bottled oxygen and nations"), ("Deaths", "Causes of death, **cause by height**, deaths by year and by peak"), ("Climbers", "Nations, the share of women, success by age and the winter summits")],
        says="**Climbing in the Himalaya has become far more successful and far less deadly.** In the 1970s 23% of the climbers above base camp reached the top and 4.0% died; in the 2020s it is 67% and 0.45%. On Everest 82% now reach the top, against 10% in the 1980s. Of its 14,548 summits 221 were made without bottled oxygen. The danger is elsewhere: among the main 8,000-metre peaks of Nepal the death rate is highest on Annapurna I (3.6%), then Dhaulagiri I and Kangchenjunga (3.0%), against 1.2% on Everest and 0.5% on Cho Oyu. Avalanches killed the most people (384), then falls (347). Women are 14% of the climbers in the 2020s. In winter on the 8,000-metre peaks before 1990 no nation had more summits than Poland (15)."),
    "ParisTrees": dict(folder="ParisTrees_December2026", pages="seven", look="**a Paris boulevard: roofs, the tower and a row of trees whose crowns are the pages**", short="the 220,281 trees looked after by the city of Paris: a map of the city drawn from its trees, species, districts, size and the remarkable ones",
        rows=[("Boulevard", "Five cards, **the map of Paris made of its trees** coloured by the most common kind, and the kinds"), ("Species", "Species with their height and girth, the kinds as a treemap, and young against old"), ("Districts", "Trees by district and the share of the six main kinds in each"), ("Size", "Trees by height and place, the average height by district, and girth against height"), ("Remarkable", "The trees the city calls remarkable, by girth, kind and district")],
        says="**One tree in five is a plane.** There are 42,564 planes, 24,770 horse chestnuts and 23,085 limes among the 220,281 trees. The plane makes up 46% of the trees in the 7th district, 43% in the 6th and 10% in the 20th. Planes are also the tallest of the common kinds, 13.8 metres on average against 10.0 for all trees. Half of the trees stand along streets and a quarter in parks and gardens. 181 trees are called remarkable, 44 of them planes; the thickest is a plane in the Buttes Chaumont, 7.4 metres around. Trees in private courtyards and state gardens are not in the register."),
}
OPEN = """## Open it

This is a Power BI project (PBIP, text files), so it opens in **Power BI Desktop** (recent version):

1. Open `{n}.pbip` from this folder (or `{n}.Report/definition.pbir`).
2. Click **Refresh now** in the banner. The data is stored inside the model, so there is nothing else to download and no file path to change.
3. To get a single file or to publish, use **File > Save as** (`.pbix`) or **Publish**. Before publishing, click the first tab: the published report opens on the page that was active.

Keep the folder path short: Windows stops at 260 characters.
"""


def git(*a):
    r = subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


for i, (n, x) in enumerate(X.items()):
    p, dst = gen.P[n], REPO / x["folder"]
    assert not dst.exists(), dst
    shutil.copytree(SRC / n, dst, ignore=shutil.ignore_patterns(".pbi", ".platform", "cache.abf", "localSettings.json"))
    names = ", ".join(f"`{m.split('=', 1)[0]}`" for m in p["m"])
    table = "\n".join(f"| {a} | {b} |" for a, b in x["rows"])
    (dst / "README.md").write_text(f"""# {p['title']}

A {x['pages']}-page Power BI report on {x['short']}.

The look is {x['look']}. The charts are native Power BI visuals; the header is one picture for each page. A collapsible Filters pane on the right filters every page.

| Page | What it shows |
|---|---|
{table}
{COMMON}

What the data says: {x['says']}

{OPEN.format(n=n)}
## Data

{p['source']}

**Things to keep in mind.** {p['about']}

## Measures

{names} are defined, with their DAX, on the About page.

The project was generated with a script and every page was checked in Power BI Desktop. The tooltips, the Filters pane and the page tabs were not clicked through automatically, so try them once after opening.
""", encoding="utf-8", newline="\n")
    f = REPO / "README.md"
    root = f.read_text(encoding="utf-8")
    line = f"- **{x['folder']}/** — Power BI project (`{n}.pbip`, {x['pages']} pages, {x['look']}) on {x['short']}\n"
    after = [m for m in re.finditer(r"^- \*\*([^/*]+)/\*\*.*\n", root, re.M) if m.group(1).lower() < x["folder"].lower()][-1]
    root = root[:after.end()] + line + root[after.end():]
    a, b = (f"A collection of {w} Power BI" for w in NUM[i:i + 2])
    assert a in root
    f.write_text(root.replace(a, b, 1), encoding="utf-8", newline="\n")
    git("add", "README.md", x["folder"])
    git("commit", "-m", f"Add Power BI project: {p['title']}")
    print(git("log", "--oneline", "-1").strip())
