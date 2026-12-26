"""Round 22: the clean table of the reports on animal medicines. python prep_PetMedicines.py RAW_DIR CLEAN_DIR"""
import json
import re
import sys
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

RAW, CLEAN = Path(sys.argv[1]) / "PetMedicines", Path(sys.argv[2])
SPECIES = {"Dog": "1 Dogs", "Cat": "2 Cats", "Cattle": "3 Cattle", "Horse": "4 Horses", "Human": "5 People"}
SUB = {s: s.lower() for s in ("Spinosad Milbemycin Ivermectin Pyrantel Moxidectin Selamectin Fluralaner Sarolaner Afoxolaner Lotilaner Praziquantel Lufenuron Imidacloprid Nitenpyram Fipronil Melarsomine Carprofen Meloxicam Deracoxib Firocoxib Grapiprant "
       "Oclacitinib Cyclosporine Bedinvetmab Frunevetmab Trilostane Maropitant Gabapentin Prednisone Enrofloxacin Cefovecin Florfenicol Pimobendan Buprenorphine Tilmicosin Eprinomectin Doramectin Velagliflozin Bexagliflozin Ceftiofur Emodepside Monensin Dexmedetomidine Ketamine Propofol Isoflurane Mometasone Xylazine Altrenogest Detomidine Dinoprost Tulathromycin Flunixin Phenylbutazone Omeprazole Insulin Amoxicillin").split()}
ATC = {"QP": "1 Against parasites", "QM": "2 Joints and inflammation", "QD": "3 Skin and itching", "QJ": "4 Against infections", "QN": "5 Nerves, pain, anaesthesia", "QA": "6 Stomach and diabetes", "QH": "7 Hormones"}
SIGN = {"Vomiting": r"^(vomiting|emesis)", "Diarrhoea": r"diarrhoea|loose stool", "Lethargy": r"^lethargy", "Not eating": r"^(anorexia|not eating|decreased appetite|inappetence)", "Seizure": r"seizure|convulsion", "Unsteady walk": r"^ataxia",
        "Itching": r"^(pruritus|itching)", "Hair loss": r"alopecia|hair loss", "Weight loss": r"^weight loss", "Behaviour change": r"^behavioural disorder|aggression|hyperactivity", "Death or euthanasia": r"^(death|sudden death|found dead)", "Allergic shock": r"^anaphyla",
        "High liver values": r"^elevated (alanine|serum alkaline|liver)|^elevated total bilirubin", "Swelling at the injection": r"^injection site (swelling|oedema|lump|mass)", "Drooling": r"^hypersalivation", "Trembling": r"^(trembling|shaking|tremor|muscle tremor)", "Fever": r"^(fever|hyperthermia)", "Drinking a lot": r"^polydipsia",
        "Accidental contact": r"^accidental exposure", "Eye irritation": r"^eye (irritation|pain|redness)", "Skin rash": r"^(rash|skin rash|hives|urticaria)|^dermatitis", "Nausea": r"^nausea", "Headache": r"^headache", "Dizziness": r"^dizziness", "Numb feeling": r"paraesthesia|hypoaesthesia|numbness|tingling", "Pain at the injection": r"^injection site pain", "Bleeding at the injection": r"^injection site bleeding",
        "Fleas not stopped": r"(lack of efficacy|ineffective).*flea", "Heartworm not stopped": r"(lack of efficacy|ineffective).*heartworm", "Ticks not stopped": r"(lack of efficacy|ineffective).*tick", "Worms not stopped": r"(lack of efficacy|ineffective).*(hook|round|tape|whip|ascarid)"}
BAD = ["Died", "Euthanized", "Recovered with Sequela", "Ongoing", "Recovered/Normal", "Outcome Unknown"]
BADN = ["1 Died", "2 Put to sleep", "3 Recovered with lasting effects", "4 Still ill", "5 Recovered", "6 Not known"]
SIGNS, SUBS = {k: re.compile(v) for k, v in SIGN.items()}, SUB
many = lambda x: x if isinstance(x, list) else [x] if x else []
first = lambda x: x[0] if isinstance(x, list) and x else x


def kind(s):
    if "Manufacturing" in s:
        return "4 Fault of the product"
    return "3 Both" if s.startswith("Both") else "1 Side effect" if s.startswith("Safety") else "2 Did not work" if s.startswith("Lack") else "5 Other"


def one(f):
    z, out = zipfile.ZipFile(f), []
    for r in json.loads(z.read(z.namelist()[0]))["results"]:
        a = r.get("animal") or {}
        g, b, drugs = a.get("age") or {}, a.get("breed") or {}, many(r.get("drug"))
        sp = a.get("species")
        terms = [str(x.get("veddra_term_name")).lower() for x in many(r.get("reaction"))]
        ing = " ".join(str(i.get("name")).lower() for x in drugs for i in many(x.get("active_ingredients")))
        st = {x.get("medical_status") for x in many(r.get("outcome"))}
        y = str(first(r.get("original_receive_date")) or "")[:4]
        age = None
        try:
            age = float(g["min"]) if g.get("unit") == "Year" else float(g["min"]) / 12 if g.get("unit") == "Month" else None
        except (KeyError, TypeError, ValueError):
            pass
        br = many(b.get("breed_component"))
        out.append((y, SPECIES.get(sp, "6 Other animals") if sp else "7 Not given", kind(r.get("type_of_information") or ""), "|".join(k for k, p in SIGNS.items() if any(p.search(t) for t in terms)), "|".join(k for k, w in SUBS.items() if w in ing),
                    "|".join(sorted({ATC.get(str(c)[:2].upper(), "8 Other") for x in drugs for c in many(x.get("atc_vet_code"))}) or ["8 Other"]), next((n for s, n in zip(BAD, BADN) if s in st), "7 Not given"),
                    int(age) if age is not None and 0 <= age < 40 else None, br[0] if len(br) == 1 else "", len(br)))
    return out


BREED = {"Retriever - Labrador": "Labrador Retriever", "Retriever - Golden": "Golden Retriever", "Shepherd Dog - German": "German Shepherd", "Terrier - Yorkshire": "Yorkshire Terrier", "Boxer (German Boxer)": "Boxer", "Shepherd Dog - Australian": "Australian Shepherd", "Dachshund (unspecified)": "Dachshund", "Poodle (unspecified)": "Poodle", "Schnauzer (unspecified)": "Schnauzer", "Spaniel - Cocker American": "Cocker Spaniel", "Terrier - Boston": "Boston Terrier",
         "Terrier - Jack Russell": "Jack Russell Terrier", "Collie - Border": "Border Collie", "Spitz - German Pomeranian": "Pomeranian", "Bulldog": "Bulldog", "Pit Bull": "Pit Bull"}


def explode(d, c, part, name, by):
    e = d[by + [c]].assign(x=d[c].str.split("|")).explode("x")
    e = e[e.x.ne("")]
    e[name] = e.x
    return e.groupby(by + ([name] if name not in by else [])).size().rename("N").reset_index().assign(Part=part)


def paw(n_by):
    """A paw print made of dots, a dot for 500 reports: dogs fill it from the big pad up, the others take the toes."""
    import math
    inside = lambda x, y: (x / 58) ** 2 + ((y + 34) / 40) ** 2 <= 1 or ((x + 24) / 30) ** 2 + ((y + 56) / 24) ** 2 <= 1 or ((x - 24) / 30) ** 2 + ((y + 56) / 24) ** 2 <= 1 or any((((x - a) * math.cos(t) + (y - b) * math.sin(t)) / 19) ** 2 + ((-(x - a) * math.sin(t) + (y - b) * math.cos(t)) / 28) ** 2 <= 1 for a, b, t in ((-68, 6, 0.4), (-25, 42, 0.12), (25, 42, -0.12), (68, 6, -0.4)))
    total, step = sum(n_by.values()), 3.0
    grid = lambda s: [(round(-110 + i * s, 2), round(-90 + j * s, 2)) for i in range(int(220 / s) + 1) for j in range(int(180 / s) + 1) if inside(-110 + i * s, -90 + j * s)]
    lo, hi = 1.0, 6.0
    for _ in range(40):
        step = (lo + hi) / 2
        lo, hi = (step, hi) if len(grid(step)) >= total else (lo, step)
    pts = sorted(grid(lo), key=lambda p: (p[0] > 44 and p[1] > -22, p[0] > 44, p[0] if p[0] > 44 and p[1] > -22 else 0))[:total]
    out, i = [], 0
    for k, n in n_by.items():
        out += [(k, *p) for p in pts[i:i + n]]
        i += n
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(8) as ex:
        rows = [x for o in ex.map(one, sorted((RAW / "zip").glob("*.zip"))) for x in o]
    d = pd.DataFrame(rows, columns="Year_text Animal Kind signs subs classes Outcome Age_no breed breeds".split())
    d["Year_no"] = pd.to_numeric(d.Year_text, errors="coerce")
    print(len(d), d.Year_no.isna().sum())
    rep = d.assign(Year_no=d.Year_no.fillna(0)).groupby(["Year_no", "Animal", "Kind", "Outcome"]).size().rename("N").reset_index().assign(Part="Report")
    rep["Year_no"] = rep.Year_no.where(rep.Year_no > 0)
    y = d[d.Year_no.notna()]
    sub = explode(y, "subs", "Substance", "Substance", ["Year_no", "Animal"])
    cl = explode(y, "classes", "Class", "Class", ["Year_no", "Animal"])
    sick = d[d.Animal.ne("7 Not given")]
    sign = explode(sick, "signs", "Sign", "Sign", ["Animal", "Kind"])
    pets = sick[sick.Animal.isin(["1 Dogs", "2 Cats"]) & sick.Age_no.lt(19) & sick.Kind.isin(["1 Side effect", "3 Both"])]
    age = pd.concat([pets.groupby(["Animal", "Age_no"]).size().rename("N").reset_index().assign(Part="Age"), explode(pets, "signs", "Age sign", "Sign", ["Animal", "Age_no"])])
    dogs = sick[sick.Animal.eq("1 Dogs") & sick.breeds.eq(1) & sick.Kind.isin(["1 Side effect", "3 Both"])].copy()
    dogs = dogs[~dogs.breed.str.contains("unknown|Crossbred|^Mixed|^Terrier .unspec", regex=True)]
    dogs["Breed"] = dogs.breed.replace(BREED)
    top = dogs.Breed.value_counts().index[:24]
    dogs = dogs[dogs.Breed.isin(top)]
    br = pd.concat([dogs.groupby("Breed").size().rename("N").reset_index().assign(Part="Breed"), explode(dogs, "signs", "Breed sign", "Sign", ["Breed"]), explode(dogs, "subs", "Breed substance", "Substance", ["Breed"]), dogs[dogs.Age_no.notna()].groupby(["Breed", "Age_no"]).size().rename("N").reset_index().assign(Part="Breed age")])
    c = d[d.Animal.ne("7 Not given")].Animal.value_counts()
    dots = paw({k: round(c[k] / 500) for k in sorted(c.index)})
    dot = pd.DataFrame(dots, columns=["Animal", "Dot_x", "Dot_y"]).assign(Part="Dot", N=1)
    dot["Dot"] = [f"Dot {i}" for i in range(1, len(dot) + 1)]
    t = pd.concat([rep, sub, cl, sign, age, br, dot])
    for k in ("Animal", "Kind", "Outcome", "Substance", "Class", "Sign", "Breed", "Dot"):
        t[k] = t[k].fillna("(all)")
    for k in ("Year_no", "Age_no", "N"):
        t[k] = t[k].astype("Int64")
    t["Year_text"] = ["(all)" if pd.isna(v) else f"Y{int(v)}" for v in t.Year_no]
    t["Animal_name"] = t.Animal.str.replace(r"^\d ", "", regex=True)
    t.to_csv(CLEAN / "petmedicines.csv", index=False)
    print(len(t), t.groupby("Part").N.sum().to_dict())
    p = lambda q, i, c: print(q.pivot_table(index=i, columns=c, values="N", aggfunc="sum").fillna(0).astype(int).to_string())
    p(rep, "Animal", "Kind"); p(rep, "Animal", "Outcome"); p(sign, "Sign", "Animal"); p(cl, "Class", "Animal")
    p(sub[sub.Year_no > 2009], "Substance", "Year_no"); p(sub[sub.Animal.eq("5 People")], "Substance", "Animal")
    print((br[br.Part.eq("Breed sign")].pivot_table(index="Breed", columns="Sign", values="N").div(br[br.Part.eq("Breed")].set_index("Breed").N, axis=0) * 100).round(1).to_string(), br[br.Part.eq("Breed")].set_index("Breed").N.to_dict())
    print((age[age.Part.eq("Age sign")&age.Animal.eq("1 Dogs")].pivot_table(index="Sign", columns="Age_no", values="N").div(age[age.Part.eq("Age")&age.Animal.eq("1 Dogs")].set_index("Age_no").N, axis=1) * 100).round(1).to_string())
    print(cl.groupby(["Year_no","Class"]).N.sum().unstack().tail(18).to_string())
