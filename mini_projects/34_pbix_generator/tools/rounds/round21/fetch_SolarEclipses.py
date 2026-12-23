"""Round 21: the Five Millennium Catalog of Solar Eclipses (NASA GSFC) as one CSV, with the catalogue pages for checks. python fetch_SolarEclipses.py RAW_DIR"""
import sys
import time
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "SolarEclipses"
RAW.mkdir(parents=True, exist_ok=True)
N = "https://naciscdn.org/naturalearth/"                       # coast lines and countries (public domain), for the map and the place names
for u in ("eclipse_besselian_from_mysqldump2.csv", "SEcat5/SEcatalog.html", "SEcat5/catkey.html", "SEcat5/SE2001-2100.html", N + "110m/physical/ne_110m_coastline.zip", N + "50m/cultural/ne_50m_admin_0_countries.zip"):
    for i in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u if u.startswith("http") else "https://eclipse.gsfc.nasa.gov/" + u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
            break
        except Exception as e:
            print("retry", u, e)
            time.sleep(5 * (i + 1))
    else:
        sys.exit("failed " + u)
    (RAW / u.split("/")[-1]).write_bytes(b)
    print(u, len(b))
