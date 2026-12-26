"""Round 23: cinemas of France, three workbooks of the CNC. python fetch_CinemasFrance.py RAW_DIR"""
import sys
import urllib.request
from pathlib import Path

RAW = Path(sys.argv[1]) / "CinemasFrance"
RAW.mkdir(parents=True, exist_ok=True)
U = {"carto2024": "https://www.cnc.fr/documents/36995/158946/Donn%C3%A9es+cartographie+2024.xlsx/92687f42-7176-81f4-3903-f84c3a92f592?t=1758534707416",          # named 2024, holds the tickets of 2025
     "list": "https://www.cnc.fr/documents/36995/158946/exploitation+-+liste+des+%C3%A9tablissements+actifs+-.xlsx/785df5b6-8c1d-fd61-6a72-548ecafa382a",
     "freq": "http://www.cnc.fr/c/document_library/get_file?uuid=083ec13f-8f23-4c2d-af55-c524788683f2&groupId=18"}
for k, u in U.items():
    b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "data-portfolio/1.0"}), timeout=120).read()
    (RAW / f"{k}.xlsx").write_bytes(b)
    print(k, len(b), b[:2])
