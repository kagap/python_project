"""Insert the Round 15 cards at the top of the portfolio page (before the newest card): the two cards of the Power BI projects published on 2026-12-14."""
from pathlib import Path

p = Path("C:/Users/Kamil/Documents/GitHub/kagap.github.io/index.html")
raw = p.read_bytes().decode("utf-8")
crlf = "\r\n" in raw
s = raw.replace("\r\n", "\n")
T = "\t" * 8
marker = (T + "<article>\n" + T + "\t<header>\n" + T + '\t\t<span class="date">November 27, 2026</span>\n'
          + T + "\t\t<h2>What the World Grows and Raises, 1961 to 2024</h2>")
assert s.count(marker) == 1, s.count(marker)

LINK = "https://app.powerbi.com/view?r="
DATE = "December 14, 2026"
cards = [
    ("images/powerbi_city_warming.jpg", "How much warmer are 40 big cities Power BI dashboard preview", "How Much Warmer Are 40 Big Cities? 1850 to 2026",
     "2001 to 2025 was 1.4 degrees warmer than 1951 to 1980 across 40 big cities (2.1 in Kyiv), and 82% of the months since 2001 were warmer than the 1961 to 1990 normal. A dark header with one stripe for every year coloured from the data, and a heat table of every city by decade.",
     "eyJrIjoiZDlkM2I0NzItMGI2Yi00NmU3LTg3YzItMWI4ZmIwMzg2MTYzIiwidCI6Ijc1ZjM5YjcwLTgxMTAtNDM0Yi1iYTU3LWFlOGY1Mzc5MjE1MCJ9", "CityWarming_NOAA_1850_2026"),
    ("images/powerbi_meteorites.jpg", "Meteorites of the world Power BI dashboard preview", "Meteorites of the World, 860 to 2013",
     "Only 2.4% of 45,638 meteorites were seen to fall, 48% were found in Antarctica, and irons are 2% of them but 85% of the mass, led by the 60-tonne Hoba. A night-sky look with stars and a comet, and a world map drawn from the meteorites.",
     "eyJrIjoiZDE1NGI1MTEtY2UzYS00ZDQwLTlkNDAtNjQ5OTZjMGEwMWQ1IiwidCI6Ijc1ZjM5YjcwLTgxMTAtNDM0Yi1iYTU3LWFlOGY1Mzc5MjE1MCJ9", "MeteoriteLandings_NASA_860_2013"),
]
out = ""
for img, alt, title, text, key, folder in cards:
    out += (T + "<article>\n" + T + "\t<header>\n" + T + f'\t\t<span class="date">{DATE}</span>\n'
            + T + f"\t\t<h2>{title}</h2>\n" + T + "\t</header>\n"
            + T + f'\t<a class="image fit"><img src="{img}" alt="{alt}" /></a>\n'
            + T + f"\t<p>{text}</p>\n" + T + '\t<ul class="actions special">\n'
            + T + f'\t\t<li><a href="{LINK}{key}" class="button" target="_blank" rel="noopener noreferrer">View Project</a></li>\n'
            + T + f'\t\t<li><a href="https://github.com/kagap/powerbi/tree/main/{folder}" class="button" target="_blank" rel="noopener noreferrer">View on GitHub</a></li>\n'
            + T + "\t</ul>\n" + T + "</article>\n")
s = s.replace(marker, out + marker, 1)
if crlf:
    s = s.replace("\n", "\r\n")
p.write_bytes(s.encode("utf-8"))
print("ok", crlf)
