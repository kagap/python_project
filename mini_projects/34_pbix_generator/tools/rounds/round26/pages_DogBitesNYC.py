"""Round 26: dog bites in New York again, on a page that was bitten. Measures and texts come from round 22."""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "round18"))
from pages1 import ch
from pages2 import heat

import pandas as pd

old = runpy.run_path(str(Path(__file__).resolve().parents[1] / "round22" / "pages_DogBitesNYC.py"))
o, f, q = old["P"]["DogBitesNYC"], old["f"], old["q"]
INK, CREAM, RED, GREEN, BLUE, VIOLET, MUST = "#17130E", "#FFF6E0", "#D9482F", "#2F8F6D", "#2E86C1", "#7A5BC7", "#E9B22C"
kpi = lambda m, size, color=INK, **k: dict(kind="kpi", m=m, size=size, color=color, font="Cooper Black", label=False, **k)
txt = lambda t, size, ink=INK, **k: dict(kind="text", text=t, size=size, ink=ink, **k)
KIND = {"1 Breed not known": INK, "2 Other mixed dog": "#E0A21C", "3 Pit bull type": RED, "4 Another named breed": GREEN}
RATE = {"1 Under 1.5": "#6E6250", "2 1.5 to 2.5": "#8FA8D8", "3 2.5 to 3.5": CREAM, "4 3.5 to 4.5": "#F2B92F", "5 4.5 or more": "#FF6A4D"}
WD, MON, CITY = old["WD"], old["MON"], old["CITY"]


def pages(clean):
    d = pd.read_csv(clean / "dogbites.csv", low_memory=False, keep_default_na=False)
    b = d[d.Breed_kind.eq("4 Another named breed") & d.Breed.ne("Other breed") & ~d.Breed.str.contains("not given")]
    top = list(b.Breed.value_counts().index[:12])
    small = ("Shih Tzu", "Chihuahua", "Yorkshire Terrier", "Maltese", "Jack Russell", "Dachshund", "Pomeranian")
    bite, area, ys = ["Part", ["Bite"]], ["Part", ["Area"]], [2014, 2026]
    return [
        dict(key="bites", tab="The bites", title="39,082 bites", free=[
            [34, 346, 880, 366, ch("columnChart", "Year_no", "Bites reported", "Reported bites by year", series="Part", legend=False, filter=bite, colors=["Part", {"Bite": INK}], years=ys, ink=INK, units=1, title_size=19)],
            [960, 452, 300, 66, kpi("Bites in 2025", 46)],
            [958, 520, 306, 56, txt("bites in 2025, almost twice\nas many as in 2020", 19, bold=True)]]),
        dict(key="breeds", tab="Breeds", title="What kind of dog?", free=[
            [46, 152, 610, 540, ch("hundredPercentStackedColumnChart", "Year_no", "Bites reported", "What the reports say about the dog, share by year", series="Breed_kind", filter=bite, colors=["Breed_kind", KIND], years=ys, labels=False, title_size=19)],
            [806, 128, 450, 392, ch("clusteredBarChart", "Breed", "Bites reported", "Named breeds apart from pit bull types", filter=["Breed", top], colors=["Breed", {n: RED if n in small else INK for n in top}], units=1, title_size=19)],
            [950, 14, 270, 76, kpi("Breed not known in 2025", 52, prec=True)],
            [946, 86, 320, 36, txt("of the 2025 reports name no breed", 16, bold=True)],
            [936, 524, 320, 50, txt("Red: small breeds. As reported,\nnot a measure of danger.", 16, bold=True)]]),
        dict(key="age", tab="Age and sex", title="Two years old", free=[
            [46, 212, 770, 482, ch("clusteredColumnChart", "Age_no", "Bites reported", "Bites by the age of the dog in full years", filter=bite, units=1, years=[-1, 21], title_size=19)],
            [908, 24, 340, 116, kpi("Males, if the sex is known", 84, prec=True)],
            [906, 142, 350, 40, txt("are male, if the sex is known", 22, bold=True)],
            [906, 500, 130, 56, kpi("Age is known", 36, prec=True)],
            [1040, 502, 220, 60, txt("of the reports give\nthe age of the dog", 18, bold=True)]]),
        dict(key="calendar", tab="Calendar", title="Summer Saturdays", free=[
            [46, 136, 892, 366, dict(heat("Weekday", "Month_name", "Bites a day", "Reported bites on an average day", [7, 12], size=15, first=150), title_size=19)],
            [980, 100, 276, 104, kpi("Saturdays in June", 72)],
            [978, 208, 260, 110, txt("bites on an average\nSaturday in June,\nthe top of the calendar", 20, bold=True)],
            [980, 372, 276, 70, kpi("Thursdays in January", 48)],
            [978, 446, 280, 60, txt("on a Thursday in January,\nhalf as many", 19, bold=True)],
            [40, 520, 630, 196, ch("clusteredColumnChart", "Weekday", "Bites a day", "Bites a day over the week", colors=["Weekday", {w: RED if w[0] == "6" else INK for w in WD}], filter=["Weekday", list(WD)], sort=["c", "Weekday", "Ascending"], title_size=19, fx={"labels": {"show": True, "fontSize": 14}, "categoryAxis": {"show": True, "fontSize": 14}, "general": {"responsive": False}})]]),
        dict(key="places", tab="Boroughs", title="Staten Island leads", free=[
            [84, 80, 600, 580, dict(kind="map", cell="Zip_area", m=["Longitude", "Latitude"], series="Rate_band", colors=RATE, title="Bites a year per 10,000 people, by zip code area", filter=area, ranges=[[-74.27, -73.68], [40.49, 40.92]], axes=False, ink=CREAM, title_size=19, fx={"bubbles": {"bubbleSize": 14}})],
            [766, 226, 490, 230, ch("clusteredBarChart", "Borough", "Bites a year per 10,000 people", "Bites a year per 10,000 people", filter=["Borough", CITY], colors=["Borough", {c: RED if c == "Staten Island" else INK for c in CITY}], title_size=19, fx={"general": {"responsive": False}})],
            [766, 464, 490, 104, txt("Bars: all bites with a borough. Dots: only bites with\na zip code, 64% of all, so their rates are too low.\nUse them to compare areas.", 17, bold=True)]]),
    ]


Q = chr(34)
day = lambda m, w: f"DIVIDE({f('Bite_n', 'Bite', q('Month_name', m) + q('Weekday', w))}, {f('Day_n', 'Day', old['FREE'] + q('Month_name', m) + q('Weekday', w))})"
Y25 = ", KEEPFILTERS({T}[Year_no] = 2025)"
P = {"DogBitesNYC": dict(o, pages=pages, style="bitten_page", about=o["about"], m=o["m"] + [
    f"Bites in 2025={f('Bite_n', 'Bite', Y25)}|#,0",
    f"Breed not known in 2025=DIVIDE({f('Bite_n', 'Bite', Y25 + q('Breed_kind', '1 Breed not known'))}, {f('Bite_n', 'Bite', Y25)})|0%",
    f"Age is known=DIVIDE({f('Bite_n', 'Bite', old['KNOWN'])}, {f('Bite_n', 'Bite')})|0%",
    f"Saturdays in June={day('06 Jun', '6 Saturday')}|0.0", f"Thursdays in January={day('01 Jan', '4 Thursday')}|0.0"])}
