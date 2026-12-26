"""Round 23: the clean table of the honey bees. python -I prep_HoneyBeesUSA.py RAW_DIR CLEAN_DIR"""
import re
import sys
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "HoneyBeesUSA", Path(sys.argv[2])
AB = dict(zip("AL AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY US".split(),
              "Alabama,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming,United States".split(",")))
rows = []
for f in sorted(RAW.glob("*on*.txt")):                                    # the yearly Honey reports; each gives two years
    if f.stat().st_size < 5000 or f.name.startswith("hcny"):
        continue
    L, year = f.read_text(encoding="latin-1").splitlines(), None
    rel = max([int(v) for v in re.findall(r"\b(?:19|20)\d\d\b", "\n".join(L[:30]))] or [0])
    for i, l in enumerate(L):
        if re.search(r"States? and United\s+States|by State and United|and Value", l) and "olor" not in l:
            m = re.search(r"\b((?:19|20)\d\d)\b(?!-)", l + " " + (L[i + 1] if i + 1 < len(L) else ""))
            year = int(m[1]) if m else year
        m = re.match(r"\s*([A-Z][A-Za-z. ]+?)\s*(?:\d/[ \d/]*)?[ .]*:\s*(.*)$", l)
        if m and year:
            n, v = AB.get(m[1].strip(" ."), m[1].strip(" .")), [float(q.replace(",", "")) for q in re.findall(r"\d[\d,]*\.?\d*|\.\d+", m[2])]
            if n in AB.values() and len(v) == 6:
                rows.append((year, rel, n, *v))
h = pd.DataFrame(rows, columns="Year_no rel State Honey_hives Yield_lb Honey_lb Stock Price_usd Value".split()).sort_values("rel").drop_duplicates(["Year_no", "State"], keep="last")
h.loc[h.Price_usd > 20, "Price_usd"] /= 100                              # cents in the older reports
assert ((h.Honey_lb * h.Price_usd / h.Value - 1).abs() < .08).all() and ((h.Honey_hives * h.Yield_lb / h.Honey_lb - 1).abs() < .06).all()
h["Honey_hives"], h["Honey_lb"], h["Value_usd"] = h.Honey_hives * 1000, h.Honey_lb * 1000, h.Value * 1000
h["Part"] = "Honey"
Q = {"Q1": "Q1 January", "Q2": "Q2 April", "Q3": "Q3 July", "Q4": "Q4 October"}
when = lambda d: pd.DataFrame({"Quarter_first_day": d.quarter.str[:4] + "-" + d.quarter.str[-2:].map({"Q1": "01", "Q2": "04", "Q3": "07", "Q4": "10"}) + "-01", "Year_no": d.quarter.str[:4].astype(int), "Season": d.quarter.str[-2:].map(Q), "State": d.state,
                               "Quarter_no": (d.quarter.str[:4].astype(int) + (d.quarter.str[-1].astype(int) - 1) / 4)})
c = pd.read_csv(RAW / "colonies.csv")
col = when(c).assign(Part="Hives", Hives=c.colonies_start, Lost=c.colonies_lost, Added=c.colonies_added, Renovated=c.colonies_renovated, Lost_pct=c.percent_lost)
s = pd.read_csv(RAW / "stressors.csv")
NAME = {"varroa_mites": "Varroa mites", "other_pests_parasites": "Other pests and parasites", "diseases": "Diseases", "pesticides": "Pesticides", "other": "Other causes", "unknown": "Unknown cause"}
st = pd.concat([when(s).assign(Part="Stress", Stressor=v, Affected_pct=s[k]) for k, v in NAME.items()])
st = st[st.Affected_pct.notna()]
o = pd.concat([col, st, h.drop(columns=["rel", "Value", "Stock"])])
for k in ("Season", "Stressor", "State"):
    o[k] = o[k].fillna("(all)")
o["Area"] = o.State.eq("United States").map({True: "United States", False: "State"})
o["Quarter_first_day"] = o.Quarter_first_day.fillna("")
for k in ("Hives", "Lost", "Added", "Renovated", "Honey_hives", "Honey_lb", "Value_usd"):
    o[k] = o[k].round().astype("Int64")
o[["Part", "Area", "State", "Year_no", "Season", "Quarter_first_day", "Quarter_no", "Hives", "Lost", "Added", "Renovated", "Lost_pct", "Stressor", "Affected_pct", "Honey_hives", "Yield_lb", "Honey_lb", "Price_usd", "Value_usd"]].to_csv(CLEAN / "bees.csv", index=False)
print(len(o), o.Part.value_counts().to_dict(), sorted(set(range(1993, 2026)) - set(h.Year_no)))
u = col[col.State == "United States"].groupby("Year_no")[["Lost", "Added"]].sum()
print(u, col[(col.State == "United States") & (col.Season == "Q1 January")].set_index("Year_no").Hives)
q = col[col.State.isin(["California", "North Dakota"]) & col.Year_no.between(2016, 2025)].groupby(["State", "Season"]).Hives.mean()
print(q)
