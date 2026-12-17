"""PubMed affiliation filters for the 25 countries and the EU, and the 124 title searches.

A paper counts for a country when at least one author affiliation matches the country's filter
(whole counting). Each filter is a PubMed query on the affiliation field [ad]. [ad] matches whole
words, so "Indiana" does not match India and "Austria" does not match Australia, but "Wales" does
match "New South Wales". Those clashes are handled with a NOT inside an OR branch, so a paper with
both a real hit and a false one still counts (see README, "Affiliation filters").

Used by test_terms.py, fetch.py and analyse.py.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def ad(*terms):
    return "(" + " OR ".join(f"{t}[ad]" if t.isalpha() else f'"{t}"[ad]' for t in terms) + ")"


# US states, full names. Left out: Georgia (also a country). "Washington" covers the state and D.C.
STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware", "Florida",
          "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland",
          "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
          "New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio",
          "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", "Tennessee", "Texas",
          "Utah", "Vermont", "Virginia", "Washington", "Wisconsin", "Wyoming", "District of Columbia"]

# Words that mark a mainland China address, used only to keep Taiwan-China collaborations (see CN).
MAINLAND = ["People's Republic of China", "PR China", "P.R. China", "Beijing", "Shanghai", "Guangzhou", "Shenzhen",
            "Wuhan", "Nanjing", "Hangzhou", "Chengdu", "Chongqing", "Tianjin", "Xi'an", "Changsha", "Zhengzhou", "Jinan",
            "Qingdao", "Shenyang", "Harbin", "Kunming", "Fuzhou", "Xiamen", "Suzhou", "Hefei", "Nanchang", "Guangdong",
            "Zhejiang", "Jiangsu", "Shandong", "Sichuan", "Hubei", "Hunan", "Henan", "Hebei", "Fujian", "Anhui",
            "Liaoning", "Jilin", "Heilongjiang", "Shaanxi", "Shanxi", "Yunnan", "Guangxi", "Guizhou", "Jiangxi",
            "Gansu", "Xinjiang", "Inner Mongolia", "Hainan", "Ningxia", "Qinghai", "Tibet", "Hong Kong", "Macau", "Macao"]

# Three-letter codes (Cureus writes "Sapporo, JPN") are used only for GB, JP and IN, where samples of the extra hits
# were all genuine. Others pick up email domains ([ad] also searches emails: aut.ac.ir, deu.edu.tr, che.utexas.edu),
# CNRS "IRL" unit numbers or the town of Bra; CAN and NOR are PubMed stopwords.
# code -> (name on the chart, GBD location name, PubMed affiliation filter)
C = {
 "US": ("United States", "United States of America",
        "(" + ad("USA", "United States", "U.S.A") + " OR " + ad(*STATES) + ")"),
 "GB": ("United Kingdom", "United Kingdom",
        "(" + ad("UK", "U.K", "United Kingdom", "GBR", "Scotland", "Northern Ireland")
        + ' OR (England[ad] NOT "New England"[ad]) OR (Wales[ad] NOT "New South Wales"[ad]))'),
 "DE": ("Germany", "Germany", ad("Germany", "Deutschland")),
 # China includes Hong Kong and Macao (as GBD's China does). "China" also appears in Taiwanese addresses
 # ("Taiwan, Republic of China", "China Medical University, Taichung"), so a paper naming Taiwan counts
 # only if it also has a mainland, Hong Kong or Macao word.
 "CN": ("China", "China",
        "((" + ad("China", "Hong Kong", "Macau", "Macao") + " NOT Taiwan[ad]) OR (Taiwan[ad] AND " + ad(*MAINLAND) + "))"),
 # "China-Japan Friendship Hospital" (Beijing, a national centre for lung disease) and similar are in China
 "JP": ("Japan", "Japan",
        '((' + ad("Japan", "JPN") + " NOT " + ad("China-Japan", "Sino-Japanese") + ") OR (" + ad("Japan", "JPN") + " AND "
        + ad("China-Japan", "Sino-Japanese") + " AND " + ad("Tokyo", "Osaka", "Kyoto", "Nagoya", "Fukuoka", "Sapporo", "Kobe",
        "Yokohama", "Sendai", "Chiba", "Hiroshima", "Okayama", "Kanagawa", "Saitama", "Niigata", "Kumamoto", "Nagasaki",
        "Kagoshima", "Tsukuba", "Hokkaido", "Kyushu", "Shizuoka", "Kanazawa", "Gunma", "Tochigi", "Ibaraki") + "))"),
 "FR": ("France", "France", ad("France")),
 "IT": ("Italy", "Italy", ad("Italy", "Italia")),
 "CA": ("Canada", "Canada", ad("Canada")),
 "AU": ("Australia", "Australia", ad("Australia")),
 "ES": ("Spain", "Spain", ad("Spain", "España", "Espana")),
 "NL": ("Netherlands", "Netherlands", ad("Netherlands")),
 "KR": ("South Korea", "Republic of Korea", ad("Korea")),
 "IN": ("India", "India", ad("India", "IND")),
 "BR": ("Brazil", "Brazil", ad("Brazil", "Brasil")),
 "SE": ("Sweden", "Sweden", ad("Sweden")),
 "CH": ("Switzerland", "Switzerland", ad("Switzerland", "Suisse", "Schweiz")),
 "BE": ("Belgium", "Belgium", ad("Belgium", "Belgique")),
 "NO": ("Norway", "Norway", ad("Norway")),
 # "Denmark Hill" is King's College Hospital and King's College London's IoPPN, London
 "DK": ("Denmark", "Denmark",
        '((Denmark[ad] NOT "Denmark Hill"[ad]) OR (Denmark[ad] AND ' + ad("Copenhagen", "Aarhus", "Odense", "Aalborg",
        "Lyngby", "Roskilde", "Herlev", "Glostrup", "Hvidovre", "Gentofte", "Esbjerg", "Vejle") + "))"),
 "PL": ("Poland", "Poland", ad("Poland", "Polska")),
 # "Beth Israel" hospitals are in Boston and New York
 "IL": ("Israel", "Israel",
        '((Israel[ad] NOT "Beth Israel"[ad]) OR (Israel[ad] AND ' + ad("Tel Aviv", "Jerusalem", "Haifa", "Rehovot",
        "Beer Sheva", "Beer-Sheva", "Ramat Gan", "Petah Tikva", "Holon", "Ariel", "Safed", "Tel-Aviv") + "))"),
 # "Ireland" also matches "Northern Ireland" (UK)
 "IE": ("Ireland", "Ireland",
        '((Ireland[ad] NOT "Northern Ireland"[ad]) OR ("Northern Ireland"[ad] AND '
        + ad("Dublin", "Cork", "Galway", "Limerick", "Maynooth", "Republic of Ireland", "Sligo", "Waterford") + "))"),
 # trial groups named "Australian and New Zealand ..." mostly give an Australian address
 "NZ": ("New Zealand", "New Zealand",
        '(("New Zealand"[ad] NOT ' + ad("Australian and New Zealand", "Australia and New Zealand") + ') OR ("New Zealand"[ad] AND '
        + ad("Auckland", "Wellington", "Christchurch", "Dunedin", "Otago", "Hamilton", "Palmerston North", "Waikato",
             "Canterbury", "Massey", "Aotearoa", "Tauranga", "Nelson", "Whangarei") + "))"),
 "FI": ("Finland", "Finland", ad("Finland")),
 "AT": ("Austria", "Austria", ad("Austria", "Österreich")),
}

# The European Union as one more "country": the 14 member states with both a national GBD file in gbd/ and a figure in
# the ME/CFS model (about 85% of the EU's people; the other 13 have neither). Papers come from one search that ORs their 14
# filters, so a paper with authors in two member states counts once. Greece and Portugal are not charted on their own,
# so their filters are only here. "Greece" also matches Greece, New York (under 0.1% of hits, checked 2026-12-14).
EU_EXTRA = {"GR": ("Greece", "Greece", ad("Greece")), "PT": ("Portugal", "Portugal", ad("Portugal"))}
EU_MEMBERS = ["AT", "BE", "DK", "FI", "FR", "DE", "GR", "IE", "IT", "NL", "PL", "PT", "ES", "SE"]
EU = ("European Union", [({**C, **EU_EXTRA})[c][1] for c in EU_MEMBERS],
      "(" + " OR ".join(({**C, **EU_EXTRA})[c][2] for c in EU_MEMBERS) + ")")

ANIMAL = "NOT (animals[mh] NOT humans[mh])"
DATES = "2021:2025[edat]"


def diseases():
    """Ordered list of (label, group, title query): 107 causes from expanded/diseases.py, 13 comparators, 4 ME/CFS and
    long COVID groups, then the 56 causes of expanded/diseases_more.py (added 2026-12-17; every named GBD disease).
    Labels match expanded/burden_interactive_2021-2025.json."""
    sys.path.insert(0, os.path.join(ROOT, "expanded"))
    sys.path.insert(0, os.path.join(ROOT, "pubmed"))
    from diseases import D as EX
    from pubs_per_year import D as PM
    EXCLUDE = {"Conduct disorder", "Tension-type headache", "Low back pain", "Neck pain"}   # as in expanded/analyse.py
    out = [(k, v["group"], v["pm"]) for k, v in EX.items() if k not in EXCLUDE]
    comp = {"HIV/AIDS": "HIV", "Schizophrenia": "Schizophrenia", "Epilepsy": "Epilepsy",
            "Parkinson's disease": "Parkinson's disease", "Bipolar disorder": "Bipolar disorder",
            "Rheumatoid arthritis": "Rheumatoid arthritis", "Type 1 diabetes": "Type 1 diabetes",
            "Psoriasis": "Psoriasis", "Endometriosis": "Endometriosis", "ALS / motor neuron disease": "ALS (rare ref.)",
            "Ulcerative colitis": "Ulcerative colitis", "Multiple sclerosis": "Multiple sclerosis",
            "Crohn's disease": "Crohn's disease"}
    out += [(k, "Infectious" if k == "HIV/AIDS" else "NCD", PM[v][0]) for k, v in comp.items()]
    me, lc = PM["ME/CFS"][0], PM["Long COVID"][0]
    G = "ME/CFS or long COVID"
    out += [("All ME/CFS (classic + post-COVID)", G, me),
            ("Non-COVID (classic) ME/CFS", G, f"({me}) NOT ({lc})"),
            ("Long COVID, incl. post-COVID ME", G, lc),
            ("Long COVID + non-COVID ME/CFS", G, f"({me}) OR ({lc})")]
    from diseases_more import M
    out += [(k, v["group"], v["pm"]) for k, v in M.items()]
    return out
