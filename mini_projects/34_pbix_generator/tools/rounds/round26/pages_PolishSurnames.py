"""Round 26: the surnames of Poland as paper cut-outs. The measures and texts are those of round 18."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import rank

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round18" / "pages1.py"))["P"]["PolishSurnames"]
RED, GREEN, BLUE, PINK, YELLOW, VIOLET, INK, PAPER, ORANGE = "#D3222A", "#1B7A3A", "#1C62AE", "#E23A86", "#FBC926", "#672C8C", "#1D1A1E", "#FBF6EA", "#D96A0B"
N = "People with the surname"
SKI = "-ski, -cki, -dzki"
one = lambda col, vals, c, hit=(), c2=RED: [col, {v: c2 if v in hit else c for v in vals}]


def pages(clean):
    d = pd.read_csv(clean / "surnames.csv", keep_default_na=False)
    a = d[d.Surname.ne("All rarer surnames")]
    size = a.groupby("Surname").People.sum().sort_values(ascending=False)
    top = list(size.index[:11])
    rare = d[d.Rarity.eq("1 Under 10 people")]
    known = d[d.Region.ne("Region not given")]
    share = lambda e: known[known.Ending.eq(e)].groupby("Region").People.sum() / known.groupby("Region").People.sum()
    ski, uk = share(SKI).sort_values(ascending=False), share("-uk").sort_values(ascending=False)
    ends = d.groupby("Ending").People.sum().drop("another ending").sort_values(ascending=False) / d.People.sum()
    k = known[known.Surname.ne("All rarer surnames")]
    at = k[k.Region.eq(k.Home_region)].groupby("Surname").People.sum() / k.groupby("Surname").People.sum()
    local = at[at > .5].sort_values(ascending=False)
    homes = k.drop_duplicates("Surname").set_index("Surname").Home_region[local.index].value_counts()
    new = list(a[a.Home_region.str.startswith("(few")].groupby("Surname").People.sum().nlargest(8).index)
    mean = lambda m, n: list(a[a.Meaning.eq(m)].groupby("Surname").People.sum().nlargest(n).index)
    animals, trades, food = mean("Animals", 12), mean("Trades and offices", 7), mean("Food and plants", 6)
    assert (top[0], ski.index[0], ski.index[-1], animals[0], food[0]) == ("Nowak", "Kuyavia-Pomerania", "Subcarpathia", "Zając", "Jabłoński") and "Kowalczyk" in trades
    rar = sorted(d.Rarity.unique())
    by = ["c", "Rarity", "Ascending"]
    reg = list(ski.index)
    return [
        dict(key="tree", tab="Tree", facts=dict(names=top, n=f"{int(size['Nowak']):,}"), free=[
            [808, 172, 450, 380, dict(ch("clusteredBarChart", "Surname", N, "The eleven names on the tree, men and women together", filter=["Surname", top], colors=one("Surname", top, GREEN, ["Nowak"]), units=1), title_size=13)],
            [818, 566, 215, 70, dict(kind="kpi", m="People counted", size=24, color=INK, label_size=12)],
            [1044, 566, 215, 70, dict(kind="kpi", m="Different surnames", size=24, color=INK, label_size=12)]]),
        dict(key="rare", tab="Rare", facts=dict(a=f"{rare.Surnames_count.sum() / d.Surnames_count.sum() * 100:.0f}%", b=f"{rare.People.sum() / d.People.sum() * 100:.0f}%"), free=[
            [40, 232, 420, 26, dict(kind="text", text="Surnames, by how many people carry them", size=14, bold=True, ink=PAPER)],
            [40, 257, 592, 364, dict(ch("clusteredBarChart", "Rarity", "Different surnames", " ", filter=["Rarity", rar], colors=one("Rarity", rar, "#F06AA5"), units=1, sort=by), ink=PAPER, title_size=14, fx={"valueAxis": {"invertAxis": True}, "categoryAxis": {"show": False}})],
            [648, 232, 592, 408, dict(ch("clusteredBarChart", "Rarity", "People counted", "People, by how common their surname is", filter=["Rarity", rar], colors=one("Rarity", rar, YELLOW), units=1, sort=by), ink=PAPER, title_size=14)]]),
        dict(key="endings", tab="Endings", facts=dict(head=f"{ski.iloc[0] * 100:.0f} in 100 end in -ski", sub=[f"in Kuyavia-Pomerania (with -cki and -dzki). In Subcarpathia it is {ski.iloc[-1] * 100:.0f}."],
                                                     ends=[f"{e.split(',')[0]}  {v * 100:.1f}%" for e, v in ends.items()]), free=[
            [530, 132, 400, 510, dict(ch("clusteredBarChart", "Region", "Share of -ski", "Surnames in -ski, -cki, -dzki", filter=["Region", reg], colors=one("Region", reg, BLUE, reg[:1])), title_size=14)],
            [944, 300, 316, 342, dict(ch("clusteredBarChart", "Region", "Share of -uk", "Surnames in -uk: the east", filter=["Region", list(uk.index[:7])], colors=one("Region", uk.index[:7], ORANGE)), title_size=14)]]),
        dict(key="home", tab="At home", facts=dict(n=str(len(local))), free=[
            [100, 230, 630, 408, dict(rank(["Surname", "Home_region"], [N, "Share in the home region"], "Share in the home region", "The most local names, 1,500 people or more", filter=["Surname", list(local.index[:15])], size=13), title_size=14)],
            [852, 48, 394, 270, dict(ch("clusteredBarChart", "Home_region", "Local surnames", "Where they stayed: local surnames by region", filter=["Home_region", list(homes.index[:7])], colors=one("Home_region", homes.index[:7], GREEN), units=1), title_size=13)],
            [852, 358, 394, 268, dict(ch("clusteredBarChart", "Surname", N, "New here: few have a permanent address", filter=["Surname", new], colors=one("Surname", new, VIOLET), units=1), title_size=13)]]),
        dict(key="meanings", tab="Meanings", facts=dict(words=["In the hare:", "Wróbel, sparrow", "Dudek, hoopoe", "Sikora, tit", "Baran, ram", "Wilk, wolf", "Lis, fox", "Mucha, fly"]), free=[
            [128, 246, 378, 356, dict(ch("clusteredBarChart", "Surname", N, "Named after an animal", filter=["Surname", animals], colors=one("Surname", animals, "#A65A22", ["Zając"]), units=1), title_size=15)],
            [692, 126, 556, 206, dict(ch("clusteredColumnChart", "Surname", N, "Named after a trade or an office", filter=["Surname", trades], colors=one("Surname", trades, BLUE, ["Kowalczyk"]), units=1, sort=["m", N, "Descending"]), title_size=14, chart_size=14, fx={"general": {"responsive": False}})],
            [910, 418, 306, 200, dict(ch("clusteredBarChart", "Surname", N, "Food and plants", filter=["Surname", food], colors=one("Surname", food, GREEN, ["Jabłoński"]), units=1), title_size=14, chart_size=14, fx={"general": {"responsive": False}})]]),
    ]


P = {"PolishSurnames": dict(OLD, pages=pages, style="wycinanki")}
