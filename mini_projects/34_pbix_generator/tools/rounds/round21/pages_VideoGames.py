"""Round 21: video games in Wikidata."""
import pandas as pd
from pages1 import ch
from pages2 import heat, rank

SRC = {"1 Has a wiki page": "#2EE6A6", "2 Only on Steam": "#FF4F79", "3 Neither": "#9A8FC4"}
FAM = {"Arcade machines": "#7FE7F5", "Atari consoles": "#D9622B", "Home computers": "#FFC933", "Sega": "#C77DFF", "Nintendo": "#FF4F79", "PlayStation": "#4DB5FF", "Xbox": "#B6F03C", "Windows, Mac, Linux": "#2EE6A6", "Phones and tablets": "#FF9142", "Other": "#9A8FC4"}
GEN = {"Action": "#FF4F79", "Adventure and story": "#C77DFF", "Role-playing": "#2EE6A6", "Shooter": "#FF9142", "Platform": "#FFC933", "Strategy": "#4DB5FF", "Simulation": "#7FE7F5", "Sports": "#B6F03C", "Racing": "#5E7CFF", "Puzzle and board": "#FF9EDB", "Fighting": "#D9622B", "Music": "#E8E2FF"}
LAND = {"Japan": "#FF4F79", "United States": "#4DB5FF", "United Kingdom": "#C77DFF", "France": "#FFC933", "Canada": "#FF9142", "Germany": "#2EE6A6", "Australia": "#B6F03C", "Sweden": "#7FE7F5", "Russia": "#FF9EDB", "Poland": "#E8E2FF", "Other countries": "#9A8FC4"}
L = dict(labels=False)


def pages(clean):
    d = pd.read_csv(clean / "games.csv", keep_default_na=False, low_memory=False)
    s = d[d.Part == "Series"].astype({"Games_n": int}).groupby("Series").Games_n.sum().nlargest(18)
    skip = ("Linux", "macOS", "Classic Mac OS", "MSX", "Apple II", "Atari 8-bit family", "TurboGrafx-16", "Game Boy Color", "PlayStation Vita", "Wii U", "Nintendo Switch 2", "Amstrad CPC", "Nintendo 3DS", "Xbox Series X and S", "GameCube")
    show = sorted(x for x in d[d.Part == "Platform"].Platform.unique() if x[5:] not in skip)                  # 30 platforms, the most that can be read
    per = ["Period", [f"{y} to {y + 4}" for y in range(1980, 2025, 5)] + ["2025 and 2026"]]
    yr = lambda a, b: ["Year_no", list(range(a, b + 1))]
    return [
        dict(key="overview", tab="Platforms", kpi=["Games with a date", "With a wiki page", "Listed on Steam only", "Peak year of games with a page", "Series of 10 games or more"], prec=[], rows=[
            [1, [[1, heat("Platform", "Year_no", "Percent of the best year", "The life of the platforms: games of the year as a percentage of its best year (30 platforms, with the year of their start)", [len(show), 47], filter=["Platform", show], size=7, first=150)]]]]),
        dict(key="years", tab="Years", title="The flood of small games", rows=[
            [1, [[1.5, ch("columnChart", "Year_no", "Games", "Games by year of release: the flood since 2014 are games known only from Steam", series="Source", filter=["Part", ["Game"]], colors=["Source", SRC], years=[1974, 2027], **L)],
                 [1, ch("columnChart", "Year_no", "With a wiki page", "Games with a wiki page: about a thousand a year, then fewer", series="Source", filter=["Source", ["1 Has a wiki page"]], colors=["Source", SRC], years=[1974, 2027], **L)]]],
            [1.1, [[1, ch("hundredPercentStackedColumnChart", "Year_no", "Releases on a platform", "Where the games were released, year by year", series="Family", filter=["Part", ["Maker"]], also=yr(1976, 2026), colors=["Family", FAM], years=[1975, 2027], **L)]]]]),
        dict(key="genres", tab="Genres", title="Genres through time", rows=[
            [1, [[1, ch("hundredPercentStackedColumnChart", "Year_no", "Games by genre", "Genres of the games with a wiki page, year by year", series="Genre_group", filter=["Part", ["Genre"]], also=yr(1976, 2026), colors=["Genre_group", GEN], years=[1975, 2027], **L)]]],
            [1.35, [[1, heat("Genre", "Period", "Share with the genre", "Share of the games with the genre: shoot 'em ups fall from 14% to under 1%, role-playing grows", [21, 10], filter=["Part", ["Genre share"]], also=per, size=9, first=170)]]]]),
        dict(key="countries", tab="Countries", title="Countries and studios", rows=[
            [1, [[1, ch("hundredPercentStackedColumnChart", "Year_no", "Games by country", "Country of origin, where it is given", series="Country", filter=["Part", ["Country"]], also=yr(1980, 2026), colors=["Country", LAND], years=[1979, 2027], **L)]]],
            [1.1, [[1, ch("clusteredBarChart", "Studio", "Games of the studio", "Studios with the most games that have a wiki page", filter=["Part", ["Studio"]], also=["Studio", list(d[d.Part == "Studio"].astype({"Games_n": int}).nlargest(12, "Games_n").Studio)], units=1)], [1.3, heat("Country", "Period", "Games by country", "Games by country and period: Japan is ahead of the United States since 1985", [len(LAND), 10], filter=["Part", ["Country"]], also=per, size=9, first=100)]]]]),
        dict(key="series", tab="Series", title="Long series", rows=[
            [1, [[1, rank(["Series"], ["Games in the series", "First year", "Last year", "Years between"], "Games in the series", "Series with 10 games or more")],
                 [1.5, [heat("Series", "Period", "Games in the series", "The longest series, by period", [18, 10], filter=["Series", list(s.index)], also=per, size=9, first=140)]]]]]),
    ]


Q = lambda part, col="Games_n": f'CALCULATE(SUM({{T}}[{col}]), KEEPFILTERS({{T}}[Part] = "{part}"))'
SR = lambda v: f'CALCULATE(SUM({{T}}[Games_n]), KEEPFILTERS({{T}}[Part] = "Game"), KEEPFILTERS({{T}}[Source] = "{v}"))'
YR = lambda f: f'CALCULATE({f}({{T}}[Year_no]), KEEPFILTERS({{T}}[Part] = "Series"))'
P = {"VideoGames": dict(csv="games.csv", pages=pages, title="Video games since 1947: 143,178 titles", style="arcade", rows="Sum rows", dims="Game,Source,Genre_group,Country,Platform,Family,Series,Studio,Year_no,Part", about="@", source="@",
    m=[f"Games with a date={Q('Game')}|#,0", f"Games={Q('Game')}|#,0", f"With a wiki page={SR('1 Has a wiki page')}|#,0", f"Listed on Steam only={SR('2 Only on Steam')}|#,0",
       f"Peak year of games with a page=MAXX(TOPN(1, CALCULATETABLE(VALUES({{T}}[Year_no]), KEEPFILTERS({{T}}[Part] = \"Game\")), {SR('1 Has a wiki page')}, DESC), {{T}}[Year_no])|0", 'Series of 10 games or more=CALCULATE(DISTINCTCOUNT({T}[Series]), KEEPFILTERS({T}[Part] = "Series"))|0',
       f"Percent of the best year={Q('Platform', 'Best_share')}|0", f"Releases on a platform={Q('Maker')}|#,0", f"Games by genre={Q('Genre')}|#,0", f"Share with the genre={Q('Genre share', 'Genre_share')}|0.0%", f"Games by country={Q('Country')}|#,0", f"Games of the studio={Q('Studio')}|#,0",
       f"Games in the series={Q('Series')}|#,0", f"First year={YR('MIN')}|0", f"Last year={YR('MAX')}|0", f"Years between={YR('MAX')} - {YR('MIN')}|0"])}
P["VideoGames"]["about"] = ("Video games that have an entry in Wikidata, the free database that volunteers fill: 143,178 games with a known year of release, up to 23 December 2026. Another 38,800 entries have no usable year or are not out yet and are left out. This is not a list of all games. Small games and games for phones are often missing, and games of the last years are still being added. "
    "Most entries of the last years come from Steam, the big shop for PC games: 96,826 games are listed on Steam and have no page in Wikipedia or its sister projects. They would drown everything else, so all pages except the first chart of the page Years use only the 38,575 games that have at least one such page. Having a page is a sign that somebody found the game worth writing about. Recent games have had less time to get one, so the fall after 2017 does not prove that fewer good games are made. "
    "The year is the earliest date in Wikidata. For a platform it is the date given for that platform; when there is none, it is the first date of the game, so later versions for other platforms can be a little too early. 5,331 pairs of game and platform where the game would be older than the platform were left out. A game counts once on each platform family, in each genre and in each country, so these numbers cannot be added up. Close relatives were joined, for example MS-DOS and DOS. "
    "On the first page 100 is the best year of the platform, not a number of games. Details are missing for many games: of the games with a page 98% have a platform, 89% a genre, 76% a country, 70% a studio and 26% a series. The shares of genres and countries use only the games where they are given. A few series have a wrong first year in Wikidata. The names of 1,088 games for adults were left out. 2026 is not complete.")
P["VideoGames"]["source"] = ("Wikidata, query service https://query.wikidata.org, retrieved on 23 December 2026. Licence: Creative Commons CC0 1.0, all structured data is in the public domain, https://www.wikidata.org/wiki/Wikidata:Licensing. "
    "Prepared: all entries of the class video game with a date of publication; 12 groups of genres and 10 families of platforms were made for this report.")
