"""Numbers for the READMEs and the cards of round 15, read from the clean files."""
import pandas as pd

S = "C:/Users/Kamil/AppData/Local/Temp/claude/8623ec700f36ec7e/1fbf58bd-8fad-498e-8fe0-7c8f5d1741d0/scratchpad/data/pbi15/clean"
m = pd.read_csv(f"{S}/meteorites.csv")
m["Year"] = m.Date.str[:4].astype(float)
print("meteorites", len(m), "mass t", round(m.Mass_g.sum() / 1e6, 1), "fell", int((m.Fall == "Seen to fall").sum()))
print("type share", (m.Type_group.value_counts(normalize=True) * 100).round(1).to_dict())
print("mass t by type", (m.groupby("Type_group").Mass_g.sum() / 1e6).round(1).sort_values(ascending=False).to_dict())
print("antarctica by decade", m[m.Area == "Antarctica"].groupby("Decade").size().to_dict())
print("share of all by decade 1960-2010", m[m.Year >= 1960].groupby("Decade").size().to_dict())
print("100kg+", int((m.Mass_class == "5 100 kg and over").sum()), "median mass g", m.Mass_g.median())
print("moon or mars", int((m.Type_group == "From the Moon or Mars").sum()), "Antarctic share of moon/mars", round((m[m.Type_group == "From the Moon or Mars"].Area == "Antarctica").mean() * 100))
print("fall by decade peak", m[m.Fall == "Seen to fall"].groupby("Decade").size().sort_values(ascending=False).head(3).to_dict())
print("oldest fall", m[m.Fall == "Seen to fall"].sort_values("Year").head(2)[["Name", "Year"]].to_dict("records"))
print("heaviest 5", m.sort_values("Mass_g", ascending=False).head(5)[["Name", "Mass_g", "Fall", "Year"]].to_dict("records"))
print("heaviest seen to fall", m[m.Fall == "Seen to fall"].sort_values("Mass_g", ascending=False).head(2)[["Name", "Mass_g", "Year"]].to_dict("records"))
c = pd.read_csv(f"{S}/cities.csv")
c["Year"] = c.Date.str[:4].astype(int)
since = c[c.Year >= 2001]
print("cities rows", len(c), "warm share since 2001", round((since.Anomaly > 0).mean() * 100, 1), "all years", round((c.Anomaly > 0).mean() * 100, 1))
a = c.groupby(["Season", "Period"]).Anomaly.mean().unstack().round(2)
print(a.to_dict("index"))
print("continent warming (2001-25 vs 1951-80)", (c[c.Year.between(2001, 2025)].groupby("Continent").Anomaly.mean() - c[c.Year.between(1951, 1980)].groupby("Continent").Anomaly.mean()).round(2).to_dict())
