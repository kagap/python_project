"""Round 19: the main colour of the works of the Art Institute of Chicago. python -I prep_art.py RAW OUT"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])

PEOPLES = "Anonymous Asante Byzantine Chancay Chimú Colima English French German Guna Han-Chinese Inca Islamic Italian Khmer Kuba Lambayeque Manchu Maya Moche Mughal Nasca Paracas Quechua Spanish Tiwanaku Wari Yoruba".split()


def family(h, s, l):
    """The name of a colour given as hue, saturation and lightness; below a saturation of 35% the warm hues are beige or brown and the cool ones grey."""
    warm = (h < 70) | (h >= 345)
    return np.select([l <= 12, l >= 93, (s < 12) & (l >= 80), s < 12, (s < 35) & warm & (l >= 62), (s < 35) & warm, s < 35, (h >= 15) & (h < 70) & (l < 35), h < 15, h < 45, h < 70, h < 165, h < 200, h < 255, h < 300, h < 345],
                     ["01 Black", "03 White", "03 White", "02 Grey", "04 Beige", "05 Brown", "02 Grey", "05 Brown", "06 Red", "07 Orange", "08 Yellow", "09 Green", "10 Turquoise", "11 Blue", "12 Purple", "13 Pink"], "06 Red")


d = pd.DataFrame(json.load(open(RAW / "art/art.json", encoding="utf-8"))).drop_duplicates("id")
c = pd.json_normalize(d.color.tolist())
h, s, l = (pd.to_numeric(c[k]).astype(float).values for k in "hsl")
print(len(d), c.describe().round(1).to_dict())
y = pd.to_numeric(d.date_end.fillna(d.date_start), errors="coerce")
txt = lambda k, n=60: d[k].fillna("Not stated").astype(str).str.replace(r"\s+", " ", regex=True).str.strip().replace("", "Not stated").str.slice(0, n)
x = pd.DataFrame({"Work_no": d.id, "Work": txt("title", 90), "Artist": txt("artist_title"), "Work_type": txt("artwork_type_title"), "Department": txt("department_title"), "Style_name": txt("style_title"), "Place": txt("place_of_origin"), "Year_made": y})
x["Artist"] = x.Artist.where(~x.Artist.str.contains(r"unknown|^Ancient |^Artist$", case=False) & ~x.Artist.isin(PEOPLES), "Not stated")          # "Ancient Roman" is a culture, not a person
x["Place"] = x.Place.replace({"Holland": "Netherlands", "Unknown Place": "Not stated"})
x["Style_name"] = x.Style_name.str.replace(r"\s*\(.*\)$", "", regex=True).map(lambda v: v[:1].upper() + v[1:]).replace({"Nineteenth century": "19th century"})
x["Colour"] = family(h, s, l)
x["Hue_deg"], x["Saturation_pct"], x["Lightness_pct"] = h.round(0), s.round(0), l.round(0)
x["Colourfulness"] = pd.to_numeric(d.colorfulness, errors="coerce").round(1).values
a, r = np.radians(np.round(h / 7.5) * 7.5), np.round(s / 6) * 6
x["Lon"], x["Lat"] = (r * np.cos(a)).round(2), (r * np.sin(a)).round(2)
x["Cell"] = (np.round(h / 7.5) * 7.5 % 360).round(1).astype(str) + " deg / " + r.astype(int).astype(str) + "%"
x["Hue_band"] = pd.cut(h, [-1, 15, 45, 70, 165, 200, 255, 300, 345, 361], labels=["1 Red", "2 Orange", "3 Yellow", "4 Green", "5 Turquoise", "6 Blue", "7 Purple", "8 Pink", "1 Red"], ordered=False).astype(str)
x["Vivid_flag"] = (s >= 60).astype(int) * ((l > 15) & (l < 90)).astype(int)
x["Colour_flag"] = x.Colour.str.split(" ").str[0].astype(int).ge(6).astype(int)
yy = x.Year_made
x["Period"] = pd.cut(yy, [-1e5, -1, 1000, 1500, 1600, 1700, 1800, 1850, 1900, 1950, 2000, 2030], labels=["01 BC", "02 1 to 1000", "03 1001 to 1500", "04 1501 to 1600", "05 1601 to 1700", "06 1701 to 1800", "07 1801 to 1850", "08 1851 to 1900", "09 1901 to 1950", "10 1951 to 2000", "11 Since 2001"]).astype(object).fillna("Not known")
x["Decade"] = np.where(yy.between(1700, 2026), yy // 10 * 10, np.nan)
x["Accent_pct"] = pd.to_numeric(c.population).values / 100
print(x.Accent_pct.describe().to_dict(), pd.to_numeric(c.population).max())
print(x.Colour.value_counts(normalize=True).round(3).to_dict(), x.Period.value_counts().to_dict(), x.Vivid_flag.mean())
for k in ("Work_type", "Department", "Style_name", "Place", "Artist"):
    print(k, x[k].value_counts().head(22).to_dict())
a = x[x.Artist != "Not stated"].groupby("Artist").Colour_flag.agg(["size", "mean"])
print(a[a["size"] >= 100].nlargest(10, "mean").round(3), x.groupby("Work_type").Colour_flag.agg(["size", "mean"]).nlargest(12, "size").round(3))
print(x.groupby("Period")[["Saturation_pct", "Lightness_pct", "Vivid_flag", "Colour_flag", "Colourfulness"]].mean().round(3))
print(x.Colourfulness.describe().to_dict(), x[["Work_no"]].nunique().to_dict())
x["Year_made"], x["Decade"] = x.Year_made.astype("Int64"), x.Decade.astype("Int64")
x.to_csv(OUT / "art.csv", index=False, encoding="utf-8", lineterminator="\n")
print(x.shape, list(x.columns))
