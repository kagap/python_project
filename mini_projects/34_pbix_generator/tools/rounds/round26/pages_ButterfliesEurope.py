"""Round 26: butterflies of Europe in a museum drawer. The measures and texts are those of round 19."""
import runpy
from pathlib import Path

import pandas as pd
from pages1 import ch
from pages2 import heat

OLD = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round19" / "pages_ButterfliesEurope.py"))["P"]["ButterfliesEurope"]
L = dict(labels=False)
ORANGE, BLUE, BROWN, RED, INK = "#D9660F", "#5B9BE0", "#8A4B1C", "#A3281C", "#2A1D12"
FA = {"Brush-footed": "#E8791E", "Whites and yellows": "#D9A900", "Blues and coppers": "#2D6FB7", "Skippers": "#5E7F35", "Swallowtails": "#A3281C", "Metalmarks": "#8A5A9E"}
KINDS = {"Comma": "pearl", "Red Admiral": "peacock", "Large White": "white", "Small Copper": "orange", "Brimstone": "yellow", "Common Blue": "blue", "Gatekeeper": "pearl", "Marbled White": "marble", "Meadow Brown": "brown", "Orange-tip": "tip", "Painted Lady": "orange", "Peacock": "peacock", "Ringlet": "brown", "Small White": "white"}


def pages(clean):
    d = pd.read_csv(clean / "butterflies.csv", keep_default_na=False)
    c, m = d[d.Part == "Country"], d[d.Part == "Month"]
    top = list(c.groupby("Butterfly").Records_count.sum().nlargest(8).index)
    real = c[c.Country != "Not clear"]
    lands = list(real.groupby("Country").Records_count.sum().nlargest(12).index)
    rich = list(real[real.Records_count >= 10].groupby("Country").size().nlargest(12).index)
    kinds = c.groupby("Family").Latin_name.nunique()
    tip = m[m.Butterfly == "Orange-tip"].groupby("Month_name").Records_count.sum()
    spring = round((tip["04 Apr"] + tip["05 May"]) / tip.sum() * 100)
    n8 = [f"{i:02d} {q}" for i, q in zip(range(3, 11), ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"])]
    peak = [q for q in sorted(c.Peak_month.unique()) if q in n8]
    y = d[d.Part == "Year"].assign(Year_no=lambda q: q.Year_no.astype(int))
    share = y[y.Latin_name == "Vanessa cardui"].groupby("Year_no").Records_count.sum() / y.groupby("Year_no").Records_count.sum() * 100
    look = dict(also=["Part", ["Month"]])
    return [
        dict(key="overview", tab="Wings", free=[
            [104, 116, 410, 250, dict(ch("clusteredBarChart", "Butterfly", "Records", "The eight most recorded", filter=["Butterfly", top], colors=["Butterfly", dict.fromkeys(top, ORANGE)], units=1000), title_size=14)],
            [826, 122, 330, 236, dict(ch("clusteredColumnChart", "Month_name", "Records by month", "They fly in July", filter=["Month_name", n8[1:7]], colors=["Month_name", {k: RED if k == "07 Jul" else ORANGE for k in n8[1:7]}], units=1000), title_size=14)],
            [366, 450, 200, 74, dict(kind="kpi", m="Records (million)", size=48, color=RED, font="Georgia", label=False, align="center", prec=True)],
            [366, 524, 200, 40, dict(kind="text", text="million records", size=15, italic=True, align="center")],
            [714, 450, 200, 74, dict(kind="kpi", m="Species", size=48, color=RED, font="Georgia", label=False, align="center")],
            [714, 524, 200, 40, dict(kind="text", text="species", size=15, italic=True, align="center")]]),
        dict(key="calendar", tab="Flying year", facts=dict(kinds=[KINDS[k] for k in sorted(KINDS)], row0=184, row=32, tip=f"{spring} of 100 records in April and May"), free=[
            [116, 96, 716, 542, dict(heat("Butterfly", "Month_name", "Share of its year", "Share of the records of each species by month", [8, 12], first=150, filter=["Butterfly", sorted(KINDS)], size=11, **look), title_size=13)],
            [868, 420, 356, 214, dict(ch("clusteredColumnChart", "Peak_month", "Species", "All species by their busiest month", units=1, filter=["Peak_month", peak], colors=["Peak_month", {k: RED if k == "07 Jul" else ORANGE for k in peak}]), title_size=13)]]),
        dict(key="years", tab="Painted Lady", facts=dict(note=[f"{share[2009]:.0f}% in 2009", f"and {share[2010]:.1f}% a year later"]), free=[
            [72, 150, 344, 210, dict(ch("columnChart", "Year_no", "Records by year", "All butterfly records by year", filter=["Part", ["Year"]], series="Part", colors=["Part", {"Year": "#7A4319"}], years=[1990, 2026], legend=False, **L), title_size=13)],
            [530, 158, 690, 474, dict(ch("columnChart", "Year_no", "Painted Lady, share of the year", "Its share of all butterfly records of the year", filter=["Part", ["Year"]], series="Part", colors=["Part", {"Year": ORANGE}], years=[1990, 2026], legend=False, **L), title_size=13)]]),
        dict(key="countries", tab="Two halves", free=[
            [146, 164, 410, 410, dict(ch("clusteredBarChart", "Country", "Records", "Most records: the United Kingdom", filter=["Country", lands], colors=["Country", dict.fromkeys(lands, BLUE)], units=1000), title_size=14)],
            [724, 164, 410, 410, dict(ch("clusteredBarChart", "Country", "Species with 10 records", "Species with ten records or more", filter=["Country", rich], colors=["Country", dict.fromkeys(rich, BROWN)], units=1), title_size=14)]]),
        dict(key="families", tab="Families", facts=dict(rows=[[k, int(kinds[k]), q] for k, q in [("Brush-footed", "orange"), ("Blues and coppers", "blue"), ("Whites and yellows", "white"), ("Skippers", "skip"), ("Swallowtails", "tail"), ("Metalmarks", "brown")]]), free=[
            [926, 100, 300, 330, dict(ch("clusteredBarChart", "Family", "Records", "Records by family", colors=["Family", FA], units=1000), title_size=14)],
            [50, 442, 1176, 194, dict(ch("columnChart", "Year_no", "Records by year", "More counting, not more butterflies: records by year", series="Family", colors=["Family", FA], filter=["Part", ["Year"]], years=[1990, 2026], **L), title_size=14)]]),
    ]


P = {"ButterfliesEurope": dict(OLD, pages=pages, style="specimen_box")}
