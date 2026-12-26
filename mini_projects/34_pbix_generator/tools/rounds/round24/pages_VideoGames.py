"""Round 24: the video games in a new look (first made in round 21)."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import heat

o = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round21" / "pages_VideoGames.py"))["P"]["VideoGames"]          # the old report: measures and source
DARK, CREAM, GOLD, RED = "#17122B", "#FFF6DC", "#FFC629", "#D8432E"
SRC = {"1 Has a wiki page": RED, "2 Only on Steam": GOLD, "3 Neither": "#FFFFFF"}
LAND = {"Japan": "#F0705A", "United States": "#5B9BF0", "United Kingdom": "#B58AE0", "France": "#3DBBA8"}          # also in the legend of the style file
T = lambda text, size, ink=DARK, **k: dict(kind="text", title="", text=text, size=size, ink=ink, card="none", bold=True, **k)


def pages(clean):
    d = pd.read_csv(clean / "games.csv", keep_default_na=False, low_memory=False)
    d["n"] = pd.to_numeric(d.Games_n)
    g, of = d[d.Part == "Game"], lambda p: d[d.Part == p]
    skip = ("Linux", "macOS", "Classic Mac OS", "MSX", "Atari 8-bit family", "TurboGrafx-16", "Game Boy Color", "PlayStation Vita", "Wii U", "Nintendo Switch 2", "Amstrad CPC", "Nintendo 3DS", "Atari ST")
    show = sorted(x for x in of("Platform").Platform.unique() if x[5:] not in skip)
    span = [f"{y} to {y + 4}" for y in range(1980, 2025, 5)] + ["2025 and 2026"]
    assert len(show) == 32
    # the numbers that are drawn or written in the sentences
    assert dict(g.groupby("Source").n.sum()) == {"1 Has a wiki page": 38575, "2 Only on Steam": 96826, "3 Neither": 7777}
    y = g.groupby(g.Year_no.astype(int)).n.sum()
    assert y.idxmax() == 2024 and y.max() == 16775 and y[y.index < 1975].sum() == EARLY
    s = of("Genre share").assign(v=lambda q: pd.to_numeric(q.Genre_share)).pivot_table(index="Genre", columns="Period", values="v", aggfunc="sum")
    assert [round(s.loc[a, b] * 100) for a, b in (("Shoot 'em up", span[0]), ("Shoot 'em up", span[8]), ("Role-playing", span[0]), ("Role-playing", span[8]))] == [14, 1, 2, 12]
    c = of("Country").pivot_table(index="Country", columns="Period", values="n", aggfunc="sum")
    assert (c.loc["Japan", span[1:]] > c.loc["United States", span[1:]]).all() and set(c.drop("Other countries")[span].sum(axis=1).nlargest(4).index) == set(LAND)
    r = of("Series").groupby("Series").n.sum()
    top = list(r.nlargest(10).index)
    assert len(r) == 216 and r["Dance Dance Revolution"] == r.max() == 63 and r.min() == 10 and r.nlargest(11).iloc[-1] < r[top].min()
    return [
        dict(key="flood", tab="Flood", title="Video games", free=[
            [20, 40, 1240, 512, dict(ch("columnChart", "Year_no", "Games", "", series="Source", filter=["Part", ["Game"]], also=["Year_no", list(range(1975, 2027))], colors=["Source", SRC], labels=False), axes=False, legend=False, card="none")],
            [660, 42, 330, 100, T("16,775 titles came out in 2024.\nMost new ones are known only\nfrom the shop Steam and have\nno wiki page.", 13.5)]]),
        dict(key="genres", tab="Genres", title="Genres", free=[
            [30, 150, 1220, 420, dict(ch("clusteredColumnChart", "Period", "Share with the genre", "", series="Genre", filter=["Period", span], also=["Genre", ["Role-playing", "Shoot 'em up"]], colors=["Genre", {"Role-playing": GOLD, "Shoot 'em up": "#3FD6E8"}], sort=["c", "Period", "Ascending"]), legend=False, ink=CREAM, card="none")],
            [620, 74, 480, 110, T("Share of the games with a known genre, in steps\nof five years. From 1980 to 1984 one game in seven\nwas a shoot 'em up. Now it is about one in a hundred,\nand one in eight was a role-playing game\nin the years 2020 to 2024.", 12.5, CREAM)]]),
        dict(key="machines", tab="Machines", title="The life of the machines", free=[
            [24, 92, 1232, 486, dict(heat("Platform", "Year_no", "Percent of the best year", "", [28, 47], filter=["Platform", show], size=8, first=150), ink=CREAM, card="#1C182C")],
            [34, 580, 1210, 30, T("Yellow = the best year of the machine, dark = few games. The number in front is the year of its start.", 12, CREAM)]]),
        dict(key="countries", tab="Countries", title="Japan leads since 1985", free=[
            [30, 150, 1220, 420, dict(ch("columnChart", "Period", "Games by country", "", series="Country", filter=["Country", list(LAND)], also=["Period", span], colors=["Country", LAND], sort=["c", "Period", "Ascending"], units=1), legend=False, card="none")],
            [720, 34, 520, 80, T("Games with a wiki page by country of origin, in steps\nof five years: the four countries with the most games.\nBefore 1985 the United States were far ahead.", 13)]]),
        dict(key="series", tab="Series", title="The longest series", free=[
            [30, 205, 1220, 385, dict(ch("clusteredColumnChart", "Series", "Games in the series", "", filter=["Series", top], colors=["Series", dict(zip(top, ["#FF8A3C", "#35C4B5", "#F07AAE", GOLD, "#8E9BE8"] * 2))], sort=["m", "Games in the series", "Descending"], units=1), ink=CREAM, card="none")],
            [740, 48, 330, 80, T("216 series have ten games\nor more. Dance Dance\nRevolution leads with 63.", 14, CREAM)]]),
    ]


EARLY = 69
P = {"VideoGames": dict(o, pages=pages, style="pixel_world",
    about=("Video games that have an entry in Wikidata, the free database that volunteers fill: 143,178 games with a known year of release from 1947 on, up to 23 December 2026. Another 38,800 entries have no usable year or are not out yet and are left out. This is not a list of all games. Small games and games for phones are often missing, and games of the last years are still being added. "
           "Flood: the years 1975 to 2026; 69 older games are in the numbers but not in the picture. 96,826 games are listed on Steam, the big shop for PC games, and have no page in Wikipedia or its sister projects. All other pages use only the 38,575 games that have at least one such page. Recent games have had less time to get one, so fewer pages do not prove that fewer good games are made. "
           "Genres: a game can have several genres; Role-playing does not hold the genre action role-playing, which Wikidata keeps apart. "
           "Machines: 100 is the best year of the platform, not a number of games; 32 platforms are shown. The year is the date given for that platform; when there is none, it is the first date of the game, so later versions for other platforms can be a little too early. 5,331 pairs of game and platform where the game would be older than the platform were left out. "
           "Countries: a game counts once in each country. Series: only series with 10 games or more in the data; a few have a wrong first year in Wikidata. "
           "Details are missing for many games: of the games with a page 98% have a platform, 89% a genre, 76% a country and 26% a series. The names of 1,088 games for adults were left out. 2026 is not complete. The pictures are drawn for this report and show no characters of real games."))}
