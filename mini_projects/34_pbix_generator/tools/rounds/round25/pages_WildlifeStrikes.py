"""Round 25: aircraft against wildlife again, as an airfield seen from above (data and texts of round 17)."""
import pandas as pd
from pages1 import ch, ratio
from pages2 import heat, rank

YELLOW, WHITE = "#FFC91F", "#FFFFFF"
n = "Strikes"


def one(col, vals, colour, **other):
    return [col, {**{v: colour for v in vals}, **other}]


def pages(clean):
    d = pd.read_csv(clean / "strikes.csv", keep_default_na=False)
    g = d.groupby("Species")[["Strikes_count", "Damage_count"]].sum().drop("Not identified")
    often = list(g.Strikes_count.nlargest(10).index)
    g = g[g.Strikes_count >= 500]; harm = list((g.Damage_count / g.Strikes_count).nlargest(10).index)
    a = d[~d.Airport.isin(["Airport not known", "Other airports"])].groupby("Airport").Strikes_count.sum()
    ports = list(a.nlargest(12).index); high = [h for h in sorted(d.Height_band.unique()) if h != "Not known"]
    d["Cost_usd"] = pd.to_numeric(d.Cost_usd); dear = list(d.sort_values("Cost_usd", ascending=False).Costly_strike[:10])
    return [
        dict(key="strikes", tab="Strikes", free=[
            [400, 380, 850, 284, dict(ch("clusteredColumnChart", "Year", n, "", years=[1990, 2026], labels=False, full=True, colors=None), ink=WHITE)],
            [640, 404, 260, 76, dict(kind="text", text="Reports each year. More reports\ndo not have to mean more collisions.\nThe last months are not complete.", size=12)]]),
        dict(key="species", tab="Species", free=[
            [34, 126, 424, 530, ch("clusteredBarChart", "Species", "Strikes, species known", "The animals hit most often", units=1, filter=["Species", often], colors=one("Species", often, WHITE))],
            [800, 22, 450, 564, ch("clusteredBarChart", "Species", "Share with damage", "Share of strikes with damage (500 reports or more)", filter=["Species", harm], colors=one("Species", harm, WHITE, **{"Canada goose": YELLOW}))]]),
        dict(key="airports", tab="Airports", free=[
            [466, 134, 772, 508, heat("Airport", "Calendar", "Strikes at the airport", "Strikes by calendar month, all years: the twelve airports with the most reports", [12, 12], first=250, filter=["Airport", ports], size=11)],
            [284, 480, 158, 150, dict(kind="text", text="Reporting is voluntary.\nA high number can\nalso mean an airport\nthat reports with care.", size=12)]]),
        dict(key="height", tab="Height", free=[
            [36, 262, 600, 402, ch("clusteredColumnChart", "Height_band", "Strikes, height known", "Strikes by height, if known", units=1, colors=one("Height_band", high, WHITE, **{high[0]: YELLOW, high[1]: YELLOW}), filter=["Height_band", high])],
            [762, 18, 490, 280, ch("clusteredColumnChart", "Height_band", "Share with damage", "Share with damage: 6% on the ground, 25% over 10,000 ft", colors=one("Height_band", high, YELLOW), filter=["Height_band", high])]]),
        dict(key="damage", tab="Damage", free=[
            [44, 92, 684, 312, rank(["Costly_strike", "Species"], ["Cost of the strike (million $)"], "Cost of the strike (million $)", "The highest reported costs, million $ adjusted for inflation", size=13, filter=["Costly_strike", dear])],
            [780, 92, 458, 312, ch("lineChart", "Year", "Share with damage", "Share of the reports with damage", years=[1990, 2026], labels=False)]]),
    ]


ABOUT = "Collisions of aircraft with wildlife reported to the Federal Aviation Administration of the United States, January 1990 to December 2026: 363,477 strikes, with the file as it stood on 18 December 2026. Reporting is voluntary and has grown a lot, so more strikes on the chart does not have to mean more collisions, and the last months are not complete. In 40 per cent of the strikes the species was not identified, and the phase, height and time of day are often missing; the charts say 'if known' and leave those out. A strike counts as damage when the report indicates damage; no word about damage counts as none, so the share is a lower limit. The cost is what was reported, repairs and other costs together, in the source's inflation-adjusted dollars; it is given for few strikes, so the true sum is higher. The 80 airports with the most strikes are named, the rest is 'Other airports'. Remarks and names from the reports are not used. The airfield is a drawing and not a real place; the numbers painted on its runways are totals that the filters do not change."
SOURCE = "FAA Wildlife Strike Database (https://wildlife.faa.gov), the full download, retrieved on 23 December 2026. Prepared: eight double rows dropped, the columns cut from 102 to 16, bands of height and time of day added, birds told from other animals by the species code of the source."
P = {"WildlifeStrikes": dict(csv="strikes.csv", title="Birds against aeroplanes: wildlife strikes, 1990 to 2026", style="runway", pages=pages, date="Date", rows="Strike rows",
    dims="Airport,State,Species,Animal_kind,Animal_size,Phase,Time_of_day,Height_band,Damaged,Calendar", about=ABOUT, source=SOURCE,
    m=["Strikes=SUM({T}[Strikes_count])|#,0", "Share with damage=" + ratio("Damage_count", "Strikes_count") + "|0.0%", "Reported cost (million $)=SUM({T}[Cost_usd]) / 1000000|#,0", "People killed=SUM({T}[Killed])|#,0",
       'Species identified=CALCULATE(DISTINCTCOUNT({T}[Species]), {T}[Species] <> "Not identified")|#,0', 'Strikes, species known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Species] <> "Not identified"))|#,0', "Strikes with damage=SUM({T}[Damage_count])|#,0",
       'Strikes at the airport=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS(NOT {T}[Airport] IN {"Airport not known", "Other airports"}))|#,0', 'Strikes, phase known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Phase] <> "Not known"))|#,0',
       'Strikes, height known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Height_band] <> "Not known"))|#,0', 'Strikes, time known=CALCULATE(SUM({T}[Strikes_count]), KEEPFILTERS({T}[Time_of_day] <> "Not known"))|#,0',
       'Cost of the strike (million $)=CALCULATE(SUM({T}[Cost_usd]), KEEPFILTERS({T}[Costly_strike] <> "Smaller or no cost")) / 1000000|#,0.0'])}
