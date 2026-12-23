"""Round 16: copy the six projects into the powerbi repo, write the READMEs and commit each project on its own (no push). The about text, source and measures come from gen.py. python place.py CLEAN_DIR BUILD_DIR"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import gen

REPO, SRC = Path("C:/Users/Kamil/Documents/GitHub/powerbi"), Path(sys.argv[2])
NUM = ["fifty-three", "fifty-four", "fifty-five", "fifty-six", "fifty-seven", "fifty-eight", "fifty-nine"]
COMMON = "| Details | The underlying rows |\n| About | The data source, the preparation, the measures with their DAX, and how to use the report |"
X = {
    "NetflixTop10": dict(folder="NetflixTop10_2021_2026", pages="seven", look="**a cinema front: the title in a light box with glowing bulbs, the pages as tickets, gold and red on a dark curtain**", short="the weekly Netflix top 10 lists of 94 countries, July 2021 to December 2026: hits, films and series by country, titles not in English and a page for Poland",
        rows=[("On now", "Five cards, the hours viewed by month, the most watched titles and the titles by region"), ("Hits", "Films by views, series by hours, **country-weeks against hours** and the most weeks at number 1"), ("Countries", "Different titles by country, **the share of titles that charted nowhere else** and how far titles travel"),
              ("Languages", "The share of hours not in English by month and year, and the biggest such titles"), ("Poland", "The series and films with the most weeks in Poland's top 10, and the titles that charted only there")],
        says="**Most hits stay at home.** 37% of the 12,710 titles charted in one country only and 8% reached more than 60. In Japan 38% of the titles on the list were on no other country's list, in South Korea 27%, in Poland 6.8%. Titles not in English took 38% of the 200.5 billion hours on the global lists, about the same in 2025 as in 2021. *Stranger Things* leads by hours (5.8 billion, all seasons), *Squid Game* by country-weeks at number 1 (1,024) and *KPop Demon Hunters* is far ahead among films (693 million views, against 172 million for the second). In Poland the longest runner is *Kitty Kotty*: 195 weeks in the top 10 and on no other country's list."),
    "DataBreaches": dict(folder="DataBreaches_HIBP_2007_2026", pages="six", look="**a case file: a manila folder on a dark desk, typewriter letters, redacted lines and a red stamp**", short="1,060 data breaches with 18.1 billion accounts from Have I Been Pwned: the largest, what leaks, how long until it is known, and passwords",
        rows=[("Case file", "Five cards, the largest breaches, and breaches and accounts by year"), ("What leaks", "**How often each kind of data is in a breach**, and the groups of data by year"), ("Delay", "The time from the breach to its entry in the database, by size and by year, and the longest hidden"), ("Passwords", "The share of breaches with passwords by year and size, and the largest of them")],
        says="**Fewer breaches hold passwords than before.** 64% of all breaches do, but 87% of those added in 2016, 45% in 2024 and 2025 and 20% in 2026. An email address is in 99%, a name in 54%, a phone number in 37%. Half of the breaches were added more than 126 days after they happened, and 163 more than three years later; the longest is the RuneScape Boards breach, 5,201 days. Ten breaches hold 40% of all accounts, the largest (Synthient credential stuffing data, 2025) 1.96 billion. The delay is the time to the entry in this database, not to the discovery."),
    "ChessPlayers": dict(folder="ChessPlayers_FIDE_December2026", pages="seven", look="**a chessboard: the pages are the squares of the first file with a piece on each, ivory cards on an ebony page**", short="all 576,961 players of the FIDE rating list of December 2026: federations, women, ages and masters",
        rows=[("Board", "Five cards, players by rating and sex, by federation and continent, active and inactive"), ("Nations", "**Federations by the average of their ten best**, many players against strong players, and grandmasters"), ("Women", "The share of women by age, open title and federation, and the average rating by age"), ("Ages", "Players by age, the share under 20 and a heat table of age by rating"), ("Masters", "The strongest active players, players by title and grandmasters by age")],
        says="**A quarter of the rated players are under 20, and one in nine is a woman or a girl.** The share of girls is 20% under the age of 10 and falls to 6% between 40 and 49 and 2.5% from 70. India has the most players (58,608), Russia the most grandmasters (183 of 1,907), and the United States the strongest ten (2720 on average, ahead of India with 2701). Poland is sixth by players (17,064), with 56 grandmasters and 13.5% women. Only 39% of the players are active. Magnus Carlsen leads the active players with 2804."),
    "WorldHeritage": dict(folder="WorldHeritage_UNESCO_1978_2026", pages="seven", look="**an aqueduct at dusk: every arch is a page and the open one is lit, cobalt and terracotta**", short="the 1,273 UNESCO World Heritage sites in 174 countries: a map of dots, countries, a timeline, the ten criteria and the sites in danger",
        rows=[("Map", "Five cards and **a map of every site drawn as dots** (no map service)"), ("Countries", "Countries and regions by number of sites, and the protected area"), ("Timeline", "New sites by year and kind, the sites so far, and regions by decade"), ("Criteria", "Sites by criterion, by criterion and region, and the criteria met per site"), ("In danger", "**The 58 sites in danger with the year they went on the list**, by country and region")],
        says="**Almost half of the list is in Europe and North America**: 591 of the 1,273 sites. Italy has 62, China 61, France 56 and Poland 18, four of them shared. 991 sites are cultural, 240 natural and 42 mixed. The most common reason is a type of building or landscape (criterion iv, 656 sites). 58 sites are in danger, 25 of them in the Arab States, which is 24.5% of the sites there and 1.2% in Europe and North America. 2000 was the busiest year with 61 new sites. The French Austral Lands and Seas alone make up a third of the protected area."),
    "FuelPrices": dict(folder="FuelPrices_Europe_2005_2026", pages="seven", look="**a petrol station: a price totem with lit digits taken from the data, the pages under it and an orange canopy**", short="the weekly prices of petrol, diesel, LPG and heating oil in the EU from the Weekly Oil Bulletin, January 2005 to December 2026: prices now, fuel against tax, Poland and its neighbours, and the shocks",
        rows=[("Prices", "Five cards, the EU average since 2005 and petrol by country now"), ("Taxes", "**What is fuel and what is tax in a litre of petrol**, and the share of tax by fuel and year"), ("Poland", "Petrol in Poland and its neighbours, and Poland against the EU average by year"), ("Shocks", "Diesel split into fuel and tax, the change in a year and **a heat table of country by year**"), ("Fuels", "Diesel, LPG and heating oil by country, and the prices before tax")],
        says="**In the week of 14 December 2026 Poland has the cheapest petrol in the EU**: 1.30 euros a litre against an average of 1.74 and 2.08 in the Netherlands. The fuel itself costs nearly the same (0.86 before tax in Poland, 0.88 on average); the difference is the tax, 34% of the price in Poland, the lowest share in the EU, and 49% on average. The EU averages of petrol (2.10) and diesel (2.24) reached their highest of the whole period on 28 September 2026, above 2022. Diesel costs 23% more than a year ago on average and 4% more in Poland."),
    "FlightDelays": dict(folder="FlightDelays_US_2025", pages="seven", look="**an airport: the title on a split-flap board and the pages as yellow gate signs**", short="all 7,001,619 US domestic flights of 2025 filed by 14 airlines: delays by hour, airline, airport and cause, and the worst days",
        rows=[("Board", "Five cards, the share of late flights day by day, and by hour, airline and airport"), ("Hours", "**A heat table of the day of the week by the hour of departure**, the average delay and cancellations by month"), ("Airlines", "The airlines compared, late against cancelled, and why they were late"), ("Airports", "The 30 busiest airports and their late flights by hour"), ("Causes", "Delay minutes by cause and month, the worst days and the flights cancelled for weather")],
        says="**Fly early.** 11% of the flights that leave between 5 and 8 in the morning arrive late and 32% of those between 17 and 20; on Sunday evening it is 38%. Over the year 22.3% were late and 1.5% were cancelled. The biggest cause is a plane that was already late (39% of the delay minutes given a cause), then the airline itself (32%); extreme weather is 6%. Frontier (27.9%) and PSA (27.5%) were late most often, Hawaiian (17.3%) and Delta (19.8%) least. Among the 30 busiest airports Dallas Fort Worth was the worst (28.7%) and Salt Lake City the best (15.8%). On 10 January 16% of the flights were cancelled, on 30 November 47% were late."),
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
