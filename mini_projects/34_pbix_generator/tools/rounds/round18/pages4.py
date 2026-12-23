"""Round 18, part 4: Seattle library, Austin shelter, food hygiene."""
import pandas as pd
from pages1 import ch, ratio
from pages2 import L, heat, rank


def seattle(clean):
    d = pd.read_csv(clean / "seattle.csv", keep_default_na=False)
    named = ["Author", [a for a in d[d.Title_loans > 0].groupby("Author").Title_loans.sum().nlargest(400).index if a not in ("(not stated)", "Various", "Various Artists")]]
    t = lambda kinds: ["Kind", kinds]
    n = "Loans of the title"
    return [
        dict(key="overview", tab="Overview", kpi=["Loans", "Loans in 2025", "Online share in 2025", "Loans of e-books in 2025", "Loans of audiobooks in 2025"], prec=["Online share in 2025"], rows=[
            [1, [[1.6, ch("areaChart", "Year", "Loans", "From the shelf to the screen", series="Way", **L)], [1, ch("clusteredBarChart", "Kind", "Loans", "What was borrowed, 2005 to 2026", units=1)]]],
            [0.9, [[1.6, ch("lineChart", "Month", "Loans", "Loans by month: the closed libraries of 2020", series="Way", **L)], [1, ch("lineChart", "Year", "Online share", "Share of online loans", **L)]]]]),
        dict(key="titles", tab="Titles", rows=[
            [1, [[1.4, rank(["Title", "Author"], [n], n, "The most borrowed titles, all formats together", filter=["Way", ["Online", "From the shelf"]], also=["Title", list(d[d.Title_loans > 0].groupby("Title").Title_loans.sum().nlargest(500).index)])], [1, ch("clusteredBarChart", "Author", n, "Authors with the most loans in the yearly top lists", filter=named, units=1)]]]]),
        dict(key="formats", tab="Formats", rows=[
            [1, [[1.4, ch("hundredPercentStackedColumnChart", "Year", "Loans", "The mix of formats", series="Kind", filter=t(["Printed book", "DVD and Blu-ray", "CD", "E-book", "Audiobook"]), **L)], [1, ch("lineChart", "Year", "Loans", "The fall of the disc", series="Kind", filter=t(["DVD and Blu-ray", "CD", "Video cassette"]), full=True, **L)]]],
            [1, [[1.4, ch("lineChart", "Year", "Loans", "The rise of the audiobook", series="Kind", filter=t(["E-book", "Audiobook"]), full=True, **L)], [1, ch("lineChart", "Year", "Loans", "The printed book holds on", filter=t(["Printed book"]), full=True, **L)]]]]),
        dict(key="lists", tab="By format", title="Favourites by format", rows=[
            [1, [[1, rank(["Title"], [n], n, "Printed books", filter=t(["Printed book"]))], [1, rank(["Title"], [n], n, "E-books", filter=t(["E-book"]))], [1, rank(["Title"], [n], n, "Audiobooks", filter=t(["Audiobook"]))], [1, rank(["Title"], [n], n, "Films and series on disc", filter=t(["DVD and Blu-ray"]))]]]]),
        dict(key="years", tab="Years", rows=[
            [1, [[1.3, ch("columnChart", "Year", "Loans", "Loans by year and way", series="Way", full=True, **L)], [1, rank(["Title", "Author"], [n + " in 2025"], n + " in 2025", "Most borrowed in 2025, all formats", filter=["Title", list(d[(d.Title_loans > 0) & d.Date.str.startswith("2025")].groupby("Title").Title_loans.sum().nlargest(60).index)], also=["Way", ["Online", "From the shelf"]])]]]]),
    ]


def austin(clean):
    d = pd.read_csv(clean / "austin.csv", keep_default_na=False)
    br = ["Breed", [b for b in d[d.Animal == "Dog"].groupby("Breed").Animals_count.sum().nlargest(32).index if b not in ("Other breeds", "(not a dog)")]]
    nm = ["Name", [n for n in sorted(d.Name.unique()) if not n.startswith("(")]]
    ages = ["Age_band", ["1 Under 2 months", "2 2 to 6 months", "3 6 to 12 months", "4 1 to 3 years", "5 4 to 7 years", "6 8 years and over"]]
    dc = ["Animal", ["Dog", "Cat"]]
    return [
        dict(key="overview", tab="Overview", kpi=["Arrivals", "Adopted", "Left alive", "Average stay (days)", "Arrivals of known animals"], prec=["Adopted", "Left alive", "Average stay (days)"], rows=[
            [1, [[1.5, ch("lineChart", "Month", "Arrivals", "Arrivals by month: every spring brings kittens", series="Animal", filter=dc, **L)], [1, ch("clusteredBarChart", "Outcome", "Arrivals", "What happened to them", units=1)]]],
            [0.9, [[1.5, ch("lineChart", "Year", "Adopted", "Share adopted", series="Animal", filter=dc, years=[2014, 2024], **L)], [1, ch("clusteredBarChart", "Came_as", "Arrivals", "How they came", units=1)]]]]),
        dict(key="homes", tab="New homes", title="Who finds a home", rows=[
            [1, [[1, ch("clusteredColumnChart", "Age_band", "Adopted", "Share adopted by age", series="Animal", filter=ages, also=dc)], [1, ch("clusteredBarChart", "Condition", "Adopted", "Share adopted by condition on arrival")]]],
            [1, [[1, ch("clusteredBarChart", "Colour", "Adopted", "Share adopted by colour, dogs and cats", filter=dc)], [1, ch("clusteredColumnChart", "Age_band", "Average stay (days)", "Average stay by age (days)", series="Animal", filter=ages, also=dc)]]]]),
        dict(key="dogs", tab="Dogs", rows=[
            [1, [[1.5, rank(["Breed"], ["Arrivals", "Adopted", "Back to the owner", "Average stay (days)"], "Adopted", "Breeds as the shelter wrote them", filter=br, sort_by="Arrivals")], [1, ch("clusteredBarChart", "Breed", "Average stay (days)", "Who waits the longest (days)", filter=br)]]]]),
        dict(key="time", tab="Seasons", rows=[
            [1, [[1, ch("lineChart", "Year", "Left alive", "Share that left alive", series="Animal", filter=dc, years=[2014, 2024], **L)], [1, ch("lineChart", "Year", "Average stay (days)", "Average stay (days)", series="Animal", filter=dc, years=[2014, 2024], **L)]]],
            [1, [[1, ch("columnChart", "Year", "Arrivals", "Arrivals by year", series="Came_as", full=True, **L)], [1, ch("clusteredColumnChart", "Hour_in", "Arrivals", "Hour of arrival", units=1)]]]]),
        dict(key="names", tab="Names", rows=[
            [1, [[1, ch("clusteredBarChart", "Name", "Arrivals", "Dogs' names", filter=nm, also=["Animal", ["Dog"]], units=1)], [1, ch("clusteredBarChart", "Name", "Arrivals", "Cats' names", filter=nm, also=["Animal", ["Cat"]], units=1)], [1, ch("clusteredBarChart", "Colour", "Arrivals", "Colours of dogs and cats", filter=dc, units=1)]]]]),
    ]


def hygiene(clean):
    d = pd.read_csv(clean / "hygiene.csv", keep_default_na=False)
    r = ["Rating", ["0", "1", "2", "3", "4", "5"]]
    big = d.groupby("Authority").Rated_count.sum()
    au = ["Authority", list(big[big >= 500].index)]
    ch_ = ["Chain", [c for c in d.Chain.unique() if not c.startswith("(") and c != "Wetherspoon"]]                  # most pubs of that chain trade under their own names
    parts = ["Part", ["Rest of England", "London and around", "Wales", "Northern Ireland"]]
    kinds = ["Restaurant/Cafe/Canteen", "Takeaway/sandwich shop", "Pub/bar/nightclub", "Hotel/bed & breakfast/guest house", "School/college/university", "Hospitals/Childcare/Caring Premises", "Mobile caterer", "Retailers - supermarkets/hypermarkets", "Retailers - other", "Other catering premises"]
    k = ["Business_type", kinds]
    return [
        dict(key="overview", tab="Overview", kpi=["Places", "Average rating", "Top rating", "Rated 0, 1 or 2", "Places rated 0"], prec=["Average rating", "Top rating", "Rated 0, 1 or 2"], rows=[
            [1, [[1, ch("clusteredColumnChart", "Rating", "Places", "Places by rating: 5 is very good, 0 needs urgent work", filter=r, units=1)], [1, ch("clusteredBarChart", "Business_type", "Rated 0, 1 or 2", "Share rated 0, 1 or 2 by kind of place", filter=k)]]],
            [0.9, [[1, ch("clusteredBarChart", "Part", "Average rating", "Average rating by part of the country", filter=parts)], [1, ch("clusteredBarChart", "Business_type", "Places", "Places by kind", units=1)]]]]),
        dict(key="kinds", tab="Kinds", title="Kinds of places", rows=[
            [1, [[1, rank(["Business_type"], ["Places", "Average rating", "Top rating", "Rated 0, 1 or 2", "Places rated 0"], "Rated 0, 1 or 2", "Kinds of places", filter=k)]]],
            [1, [[1, dict(kind="hundredPercentStackedBarChart", cat="Business_type", m="Places", title="The ratings of each kind", series="Rating", filter=r, also=k, labels=False, colors=["Rating", {"0": "#D7263D", "1": "#FF7B6B", "2": "#FFB84D", "3": "#F3E08A", "4": "#C5E8A5", "5": "#6FBF78"}])]]]]),
        dict(key="towns", tab="Councils", rows=[
            [1, [[1, rank(["Authority"], ["Rated 0, 1 or 2", "Average rating", "Rated places"], "Rated 0, 1 or 2", "The largest share of low ratings, 500 rated places or more", filter=au)], [1, rank(["Authority"], ["Top rating", "Average rating", "Rated places"], "Top rating", "The largest share of fives, 500 rated places or more", filter=au)]]]]),
        dict(key="chains", tab="Chains", rows=[
            [1, [[1, rank(["Chain"], ["Rated places", "Average rating", "Top rating", "Rated 0, 1 or 2"], "Top rating", "Known chains by the share of fives", filter=ch_)], [1, ch("clusteredBarChart", "Chain", "Rated places", "Places of the chains", filter=ch_, units=1)]]]]),
        dict(key="why", tab="Reasons", title="What the points are for", rows=[
            [1, [[1, ch("clusteredColumnChart", "Rating", ["Food handling (points)", "Building and cleanliness (points)", "Management (points)"], "Penalty points by rating: 0 is the best", filter=r)], [1, ch("clusteredBarChart", "Business_type", ["Food handling (points)", "Building and cleanliness (points)", "Management (points)"], "Penalty points by kind of place", filter=k)]]],
            [0.9, [[1, ch("clusteredColumnChart", "Year", "Rated places", "Year of the rating now in force", filter=["Year", list(range(2016, 2027))], units=1)], [1, ch("lineChart", "Year", "Rated 0, 1 or 2", "Low ratings by year of the inspection", filter=["Year", list(range(2016, 2027))])]]]]),
    ]


pts = lambda c: f"DIVIDE(SUM({{T}}[{c}]), SUM({{T}}[Scored_count]))|0.0"
y25 = lambda f="": f"CALCULATE(SUM({{T}}[Loans_count]), YEAR({{T}}[Date]) = 2025{f})"
P = {
    "SeattleLibrary": dict(csv="seattle.csv", pages=seattle, title="What Seattle borrows, 2005 to 2026", style="bookcase", rows="Loan rows", dims="Way,Kind,Title,Author", date="Date",
        about="Loans of the Seattle Public Library from April 2005 to 2026. The library publishes the number of loans of every title in every month; the server of the city summed them for this report, so the totals are complete. The titles are the 1,500 most borrowed records of each year; a title that sold steadily but never reached a yearly list is missing, and the loans of a title in the years when it was not on the list are not counted, so the numbers of titles and authors are a lower limit. The formats of one title (printed, e-book, audiobook) were put together by name, so two different works of the same name are one. Headphones, laptops, hot spots and records without a title were left out of the lists but not of the totals. A renewal may count as a loan. The libraries were closed from March 2020 and reopened step by step. The newest year is not complete.",
        source="Checkouts by Title, The Seattle Public Library, City of Seattle Open Data (https://data.seattle.gov/Community/Checkouts-by-Title/tmmm-ytt6), public domain, retrieved on 23 December 2026. Prepared: monthly sums by format, yearly lists of titles joined and cleaned.",
        m=["Loans=SUM({T}[Loans_count])|#,0", "Loans in 2025=" + y25() + "|#,0", "Online share in 2025=DIVIDE(" + y25(', {T}[Way] = "Online"') + ", " + y25() + ")|0.0%", "Loans of e-books in 2025=" + y25(', {T}[Kind] = "E-book"') + "|#,0", "Loans of audiobooks in 2025=" + y25(', {T}[Kind] = "Audiobook"') + "|#,0",
           'Online share=DIVIDE(CALCULATE(SUM({T}[Loans_count]), {T}[Way] = "Online"), SUM({T}[Loans_count]))|0.0%', 'Loans of the title=VAR n = CALCULATE(SUM({T}[Title_loans]), KEEPFILTERS({T}[Title] <> "(all titles)")) RETURN IF(n > 0, n)|#,0',
           'Loans of the title in 2025=VAR n = CALCULATE(SUM({T}[Title_loans]), KEEPFILTERS({T}[Title] <> "(all titles)"), KEEPFILTERS(YEAR({T}[Date]) = 2025)) RETURN IF(n > 0, n)|#,0']),
    "AustinShelter": dict(csv="austin.csv", pages=austin, title="Austin's animal shelter: who found a home", style="shelter", rows="Animal rows", dims="Animal,Came_as,Condition,Age_band,Breed,Colour,Name,Outcome,Hour_in", date="Date",
        about="Arrivals at the Austin Animal Center, Texas, from 1 October 2013 to 4 May 2025: 173,770. An animal that came twice is counted twice; 'arrivals of known animals' are those of an animal that had been there before. The outcome is the first one recorded after the arrival and before the next arrival; animals without one (most of them still in the shelter when the data end) are left out of the shares, and the lines by year stop at 2024. 'Left alive' means adopted, back with the owner or moved to a partner organisation; what happened there is not known. The source changed its system in 2025, and the newer data are in another set that is not used here, so 2025 is a part of a year. The breed is what the staff judged by looking, often a guess for a mixed dog, and only the first breed is used; the age is an estimate too. Austin has had a no-kill policy since 2010, so its numbers are better than those of many shelters in the United States. Stays over 1,500 days are left out of the average.",
        source="Austin Animal Center Intakes and Outcomes, October 2013 to May 2025, City of Austin Open Data (https://data.austintexas.gov, wter-evkm and 9t4d-g238), public domain, retrieved on 23 December 2026. Prepared: intakes matched with their outcomes, ages, breeds and colours grouped, summed by month.",
        m=["Arrivals=SUM({T}[Animals_count])|#,0", "Adopted=" + ratio("Adopted_count", "Known_count") + "|0.0%", 'Left alive=DIVIDE(CALCULATE(SUM({T}[Animals_count]), KEEPFILTERS({T}[Outcome] IN {"Adopted", "Back to the owner", "Moved to a partner"})), SUM({T}[Known_count]))|0.0%', "Average stay (days)=" + ratio("Stay_sum", "Stay_n") + "|0.0",
           "Arrivals of known animals=SUM({T}[Return_count])|#,0", 'Back to the owner=DIVIDE(CALCULATE(SUM({T}[Animals_count]), KEEPFILTERS({T}[Outcome] = "Back to the owner")), SUM({T}[Known_count]))|0.0%']),
    "FoodHygiene": dict(csv="hygiene.csv", pages=hygiene, title="Would you eat here? Food hygiene in the UK", style="menuboard", rows="Hygiene rows", dims="Part,Business_type,Rating,Chain,Authority,Year",
        about="Food hygiene ratings of 616,882 places on 23 December 2026. Inspectors of the local councils give a rating from 5 (hygiene standards are very good) to 0 (urgent improvement is required) in England, Wales and Northern Ireland. Scotland has another scheme with a pass or 'improvement required', so its places are counted but have no part in averages. Places that wait for the first inspection or are exempt are 'Not rated'. A rating describes the day of the inspection: a poor place may be better by now, and it says nothing about the taste of the food. Low-rated places are inspected more often, and many ask for a new visit, so few old ratings are low. The parts of the country come from the postcode; places at private addresses have none. The chains were found by words in the name, so a few branches may be missed or wrong. Single places are not named in this report.",
        source="Food Hygiene Rating Scheme open data, Food Standards Agency (https://ratings.food.gov.uk/open-data), 363 files, Open Government Licence v3.0, Crown copyright, retrieved on 23 December 2026. Prepared: places counted by council, kind, rating, chain and year.",
        m=["Places=SUM({T}[Places_count])|#,0", "Average rating=" + ratio("Rating_sum", "Rated_count") + "|0.00", "Top rating=" + ratio("Top_count", "Rated_count") + "|0.0%", "Rated 0, 1 or 2=" + ratio("Bad_count", "Rated_count") + "|0.0%", 'Places rated 0=CALCULATE(SUM({T}[Places_count]), {T}[Rating] = "0")|#,0', "Rated places=SUM({T}[Rated_count])|#,0",
           "Food handling (points)=" + pts("Hygiene_sum"), "Building and cleanliness (points)=" + pts("Building_sum"), "Management (points)=" + pts("Management_sum")]),
}
