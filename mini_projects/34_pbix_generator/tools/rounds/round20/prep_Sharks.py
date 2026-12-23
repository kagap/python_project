"""Round 20: sharks, counts of OBIS records. A row belongs to one Part: a species in a square of the sea, in a year, in a depth band or in a band of water temperature. python -I prep_Sharks.py RAW OUT"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]) / "Sharks", Path(sys.argv[2])
NAMES = """Squalus acanthias=Spiny dogfish|Scyliorhinus canicula=Small-spotted catshark|Carcharhinus leucas=Bull shark|Carcharhinus melanopterus=Blacktip reef shark|Carcharhinus amblyrhynchos=Grey reef shark|Galeorhinus galeus=Tope|Prionace glauca=Blue shark|Squalus suckleyi=Pacific spiny dogfish|Carcharhinus limbatus=Blacktip shark|Triakis semifasciata=Leopard shark|Heterodontus francisci=Horn shark|Alopias vulpinus=Common thresher|Cephaloscyllium ventriosum=Swell shark|Squatina californica=Pacific angelshark|Negaprion acutidens=Sicklefin lemon shark|Galeus melastomus=Blackmouth catshark|Heterodontus portusjacksoni=Port Jackson shark|Notorynchus cepedianus=Broadnose sevengill shark|Cetorhinus maximus=Basking shark|Galeocerdo cuvier=Tiger shark|Hexanchus griseus=Bluntnose sixgill shark|Triaenodon obesus=Whitetip reef shark|Squalus megalops=Shortnose spurdog|Carcharhinus falciformis=Silky shark|Orectolobus maculatus=Spotted wobbegong|Carcharhinus plumbeus=Sandbar shark|Glyphis glyphis=Speartooth shark|Carcharhinus albimarginatus=Silvertip shark|Rhincodon typus=Whale shark|Etmopterus spinax=Velvet belly lanternshark|Centroscyllium fabricii=Black dogfish|Sphyrna mokarran=Great hammerhead|Carcharodon carcharias=Great white shark|Carcharhinus acronotus=Blacknose shark|Carcharhinus brachyurus=Copper shark|Schroederichthys bivius=Narrowmouth catshark|Deania calceus=Birdbeak dogfish|Carcharhinus amboinensis=Pigeye shark|Mustelus antarcticus=Gummy shark|Carcharhinus tilstoni=Australian blacktip shark|Isurus oxyrinchus=Shortfin mako|Mustelus asterias=Starry smooth-hound|Etmopterus granulosus=Southern lanternshark|Carcharhinus obscurus=Dusky shark|Carcharhinus sorrah=Spottail shark|Mustelus canis=Dusky smooth-hound|Sphyrna lewini=Scalloped hammerhead|Scyliorhinus stellaris=Nursehound|Centroselachus crepidater=Longnose velvet dogfish|Carcharhinus fitzroyensis=Creek whaler|Paragaleus pectoralis=Atlantic weasel shark|Etmopterus lucifer=Blackbelly lanternshark|Cephaloscyllium laticeps=Australian swellshark|Rhizoprionodon taylori=Australian sharpnose shark|Lamna nasus=Porbeagle|Dalatias licha=Kitefin shark|Cephaloscyllium isabella=Draughtsboard shark|Rhizoprionodon terraenovae=Atlantic sharpnose shark|Carcharhinus longimanus=Oceanic whitetip shark|Centroscymnus owstonii=Roughskin dogfish|Mustelus lenticulatus=Spotted estuary smooth-hound|Mustelus mustelus=Common smooth-hound|Carcharias taurus=Sand tiger shark|Holohalaelurus regani=Izak catshark|Ginglymostoma cirratum=Nurse shark|Rhizoprionodon acutus=Milk shark|Somniosus pacificus=Pacific sleeper shark|Sphyrna zygaena=Smooth hammerhead|Centrophorus squamosus=Leafscale gulper shark|Sphyrna tiburo=Bonnethead|Somniosus microcephalus=Greenland shark|Lamna ditropis=Salmon shark|Centroscymnus coelolepis=Portuguese dogfish|Negaprion brevirostris=Lemon shark|Squatina squatina=Angelshark|Stegostoma tigrinum=Zebra shark|Mitsukurina owstoni=Goblin shark|Megachasma pelagios=Megamouth shark|Chlamydoselachus anguineus=Frilled shark|Isistius brasiliensis=Cookiecutter shark|Alopias superciliosus=Bigeye thresher|Alopias pelagicus=Pelagic thresher|Isurus paucus=Longfin mako|Carcharhinus perezi=Caribbean reef shark|Carcharhinus galapagensis=Galapagos shark|Carcharhinus brevipinna=Spinner shark|Carcharhinus signatus=Night shark|Carcharhinus altimus=Bignose shark|Carcharhinus isodon=Finetooth shark|Carcharhinus porosus=Smalltail shark|Pseudocarcharias kamoharai=Crocodile shark|Nebrius ferrugineus=Tawny nurse shark|Pristiophorus cirratus=Longnose sawshark|Pristiophorus nudipinnis=Shortnose sawshark|Heptranchias perlo=Sharpnose sevengill shark|Hexanchus nakamurai=Bigeye sixgill shark|Oxynotus centrina=Angular roughshark|Echinorhinus brucus=Bramble shark|Echinorhinus cookei=Prickly shark|Odontaspis ferox=Smalltooth sand tiger|Hemiscyllium ocellatum=Epaulette shark|Orectolobus ornatus=Ornate wobbegong|Orectolobus halei=Gulf wobbegong|Eucrossorhinus dasypogon=Tasselled wobbegong|Glyphis garricki=Northern river shark|Glyphis gangeticus=Ganges shark|Squatina dumeril=Atlantic angelshark|Squatina australis=Australian angelshark|Mustelus californicus=Grey smooth-hound|Mustelus henlei=Brown smooth-hound|Mustelus schmitti=Narrownose smooth-hound|Mustelus punctulatus=Blackspotted smooth-hound|Hemipristis elongata=Snaggletooth shark|Loxodon macrorhinus=Sliteye shark|Sphyrna corona=Scalloped bonnethead|Sphyrna tudes=Smalleye hammerhead|Sphyrna media=Scoophead|Eusphyra blochii=Winghead shark|Squatina oculata=Smoothback angelshark|Squatina aculeata=Sawback angelshark|Isogomphodon oxyrhynchus=Daggernose shark|Carcharhinus hemiodon=Pondicherry shark|Heterodontus galeatus=Crested horn shark|Deania profundorum=Arrowhead dogfish|Apristurus brunneus=Brown catshark|Parmaturus xaniurus=Filetail catshark|Pseudotriakis microdon=False catshark|Scymnodon ringens=Knifetooth dogfish|Centrophorus granulosus=Gulper shark|Lamiopsis temminckii=Broadfin shark|Leptocharias smithii=Barbeled houndshark|Haploblepharus edwardsii=Puffadder shyshark|Haploblepharus pictus=Dark shyshark|Poroderma africanum=Pyjama shark|Poroderma pantherinum=Leopard catshark|Triakis megalopterus=Spotted gully shark|Asymbolus analis=Australian spotted catshark|Squalus cubensis=Cuban dogfish|Squalus mitsukurii=Shortspine spurdog|Squalus blainville=Longnose spurdog|Squalus chloroculus=Greeneye spurdog"""
NAMES = dict(q.split("=") for q in NAMES.split("|"))
FAM = {**dict.fromkeys(["Carcharhinidae", "Galeocerdonidae"], "Requiem sharks"), **dict.fromkeys(["Scyliorhinidae", "Pentanchidae", "Proscylliidae", "Pseudotriakidae", "Atelomycteridae"], "Catsharks"), **dict.fromkeys(["Triakidae", "Leptochariidae", "Hemigaleidae"], "Houndsharks"), "Sphyrnidae": "Hammerheads"}
ORD = {"Squaliformes": "Dogfish and lanternsharks", "Echinorhiniformes": "Dogfish and lanternsharks", "Lamniformes": "Mackerel sharks", "Orectolobiformes": "Carpet sharks", "Heterodontiformes": "Horn, cow and angel sharks", "Hexanchiformes": "Horn, cow and angel sharks", "Squatiniformes": "Horn, cow and angel sharks", "Pristiophoriformes": "Horn, cow and angel sharks"}
RED = {"CR": "1 Critically endangered", "EN": "2 Endangered", "VU": "3 Vulnerable"}
DEEP = ["1 0 to 20 m", "2 20 to 50 m", "3 50 to 100 m", "4 100 to 200 m", "5 200 to 500 m", "6 500 to 1,000 m", "7 Over 1,000 m"]
WARM = ["1 Under 5 C", "2 5 to 10 C", "3 10 to 15 C", "4 15 to 20 C", "5 20 to 25 C", "6 Over 25 C"]
kinds = [k for k in json.load(open(RAW / "kinds.json", encoding="utf-8")) if k.get("taxonRank") == "Species" and k["records"] > 0]
data = json.load(open(RAW / "species.json", encoding="utf-8"))
band = lambda v, edges, names: names[int(np.searchsorted(edges, v, "right"))]
rows = []
for k in kinds:
    b = dict(Shark=NAMES.get(k["species"], k["species"]), Latin=k["species"], Group=FAM.get(k["family"]) or ORD[k["order"]], Red_list=RED.get(k.get("category"), "4 No threatened class given"))
    v = data[str(k["taxonID"])]
    rows += [dict(b, Part="Place", Lon=o, Lat=a, N_count=n) for o, a, n in v["grid"]] + [dict(b, Part="Year", Year_seen=y["year"], N_count=y["records"]) for y in v["years"] if y["year"]]
    rows += [dict(b, Part="Depth", Depth_band=band(q["from"], [20, 50, 100, 200, 500, 1000], DEEP), N_count=q["records"]) for q in v["env"]["depth"] if q["records"] and q["from"] < 5000]
    rows += [dict(b, Part="Water", Water_band=band(q["sst"], [5, 10, 15, 20, 25], WARM), N_count=q["records"]) for q in v["env"]["sst"] if q["records"]]
x = pd.DataFrame(rows)
s = 4
la, lo = np.floor(x.Lat / s) * s + s / 2, np.floor(x.Lon / s) * s + s / 2
x["Cell"] = np.where(x.Part == "Place", la.astype(str) + " / " + lo.astype(str), "No place in this row")
x["Cell_lat"], x["Cell_lon"] = la, lo
x["Year_seen"] = x.Year_seen.astype("Int64")
x["Decade"] = (x.Year_seen // 10 * 10).astype("Int64")
rich = x[x.Part == "Place"].groupby("Cell").Latin.nunique()
x["Richness"] = x.Cell.map(pd.cut(rich, [0, 1, 4, 9, 19, 39, 999], labels=["1 One", "2 2 to 4", "3 5 to 9", "4 10 to 19", "5 20 to 39", "6 40 and more"]).astype(str)).fillna("No place in this row")
for c, t in (("Depth_band", "No depth in this row"), ("Water_band", "No temperature in this row")):
    x[c] = x[c].fillna(t)
x = x.groupby([c for c in x.columns if c not in ("Lon", "Lat", "N_count")], dropna=False, as_index=False).N_count.sum()
x.to_csv(OUT / "sharks.csv", index=False, encoding="utf-8", lineterminator="\n")
p, y, d, w = (x[x.Part == q] for q in ("Place", "Year", "Depth", "Water"))
print(x.shape, {q: int(x[x.Part == q].N_count.sum()) for q in x.Part.unique()}, sum(k["records"] for k in kinds), p.Cell.nunique(), rich.nlargest(6).to_dict(), p.drop_duplicates("Cell").Richness.value_counts().to_dict())
print("unmatched names", set(NAMES) - set(x.Latin), "twice", x.drop_duplicates("Latin").Shark.str.lower().value_counts().loc[lambda q: q > 1].to_dict())
u = x.drop_duplicates("Latin")
print(pd.crosstab(u.Group, u.Red_list).assign(rec=p.groupby("Group").N_count.sum()))
print(d.pivot_table(index="Group", columns="Depth_band", values="N_count", aggfunc="sum").pipe(lambda q: q.div(q.sum(axis=1), axis=0)).round(2).to_string())
print(w.pivot_table(index="Group", columns="Water_band", values="N_count", aggfunc="sum").pipe(lambda q: q.div(q.sum(axis=1), axis=0)).round(2).to_string())
print(d.groupby("Depth_band").agg(n=("N_count", "sum"), s=("Latin", "nunique")))
print(y.groupby("Decade").N_count.sum().to_dict(), (y[y.Year_seen >= 2010].N_count.sum() / y.N_count.sum()), y.Year_seen.min())
print(p.groupby("Shark").Cell.nunique().nlargest(12).to_dict())
print(p[p.Shark.isin(["Great white shark", "Whale shark", "Tiger shark", "Basking shark", "Greenland shark", "Great hammerhead"])].groupby("Shark").agg(n=("N_count", "sum"), c=("Cell", "nunique")))
print(u[u.Red_list.str[0] == "1"].merge(p.groupby("Latin").N_count.sum().rename("n"), left_on="Latin", right_index=True)[["Shark", "n"]].sort_values("n").to_string())
print("one record", (p.groupby("Latin").N_count.sum() == 1).sum(), "under 10", (p.groupby("Latin").N_count.sum() < 10).sum())
