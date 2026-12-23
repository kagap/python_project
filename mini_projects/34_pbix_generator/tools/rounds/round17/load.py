"""Round 17: turn the raw files into pickles, one source at a time. python load.py RAW faa|lfb|ucdp|himalaya|imdb"""
import io
import struct
import sys
import zipfile
from pathlib import Path

import pandas as pd

RAW, what = Path(sys.argv[1]), sys.argv[2]


def dbf(z, name):
    """A FoxPro table as text columns (memo fields are left out)."""
    b = z.read(name)
    n, head, size = struct.unpack("<IHH", b[4:12])
    cols, p, off = [], 32, 1
    while b[p] != 0x0D:
        cols.append((b[p:p + 11].split(b"\0")[0].decode(), chr(b[p + 11]), off, b[p + 16]))
        off += b[p + 16]
        p += 32
    rows = [b[head + i * size:head + (i + 1) * size] for i in range(n)]
    rows = [r for r in rows if r[:1] != b"*"]
    return pd.DataFrame({c: [r[o:o + w].decode("cp1252", "replace").strip() for r in rows] for c, t, o, w in cols if t in "CNDLF"})


if what == "himalaya":
    z = zipfile.ZipFile(RAW / "himalaya/h.zip")
    for t in ("exped", "members", "peaks"):
        dbf(z, f"Himalayan Database/HIMDATA/{t}.DBF").to_pickle(RAW / f"himalaya/{t}.pkl")
elif what == "ucdp":
    z = zipfile.ZipFile(RAW / "ucdp/ged261-csv.zip")
    pd.read_csv(z.open(z.namelist()[0]), low_memory=False).to_pickle(RAW / "ucdp/ged.pkl")
    z = zipfile.ZipFile(RAW / "ucdp/orgviolence.zip")
    pd.read_csv(z.open(z.namelist()[0])).to_pickle(RAW / "ucdp/cy.pkl")
elif what == "lfb":
    pd.read_excel(RAW / "lfb/animals.xlsx").to_pickle(RAW / "lfb/animals.pkl")
elif what == "faa":
    from openpyxl import load_workbook
    ws = load_workbook(io.BytesIO(zipfile.ZipFile(RAW / "faa/database_excel.zip").read("Public.xlsx")), read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = next(it)
    pd.DataFrame(list(it), columns=head).to_pickle(RAW / "faa/strikes.pkl")
elif what == "imdb":
    r = pd.read_csv(RAW / "imdb/title.ratings.tsv.gz", sep="\t")
    b = pd.concat(c[c.tconst.isin(set(r.tconst))] for c in pd.read_csv(RAW / "imdb/title.basics.tsv.gz", sep="\t", quoting=3, na_values="\\N", dtype=str, chunksize=1_000_000))
    b.merge(r, on="tconst").to_pickle(RAW / "imdb/titles.pkl")
    e = pd.read_csv(RAW / "imdb/title.episode.tsv.gz", sep="\t", na_values="\\N", dtype=str)
    e.merge(r, on="tconst").to_pickle(RAW / "imdb/episodes.pkl")
