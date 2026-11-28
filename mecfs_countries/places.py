"""Find the country in a free-text affiliation string, e.g.
"Department of Medicine, Griffith University, Gold Coast, QLD, Australia." -> "AU".

Used by assign.py. Only the standard library. Names are matched as whole words, longest first, so
"New South Wales" wins over "Wales" and "Papua New Guinea" over "Guinea". When several countries are
named, the one nearest the end of the first affiliation counts (addresses end with the country).
"""
import re

# ISO 3166 alpha-2 -> English short name (the names used on the chart)
NAMES = {
 "US": "United States", "GB": "United Kingdom", "AU": "Australia", "CA": "Canada", "NO": "Norway", "SE": "Sweden",
 "DK": "Denmark", "FI": "Finland", "IS": "Iceland", "NL": "Netherlands", "BE": "Belgium", "DE": "Germany",
 "FR": "France", "ES": "Spain", "PT": "Portugal", "IT": "Italy", "CH": "Switzerland", "AT": "Austria", "IE": "Ireland",
 "LU": "Luxembourg", "PL": "Poland", "CZ": "Czechia", "SK": "Slovakia", "HU": "Hungary", "SI": "Slovenia",
 "HR": "Croatia", "RS": "Serbia", "BA": "Bosnia and Herzegovina", "RO": "Romania", "BG": "Bulgaria", "GR": "Greece",
 "CY": "Cyprus", "MT": "Malta", "EE": "Estonia", "LV": "Latvia", "LT": "Lithuania", "UA": "Ukraine", "BY": "Belarus",
 "RU": "Russia", "TR": "Turkey", "IL": "Israel", "IR": "Iran", "IQ": "Iraq", "SA": "Saudi Arabia", "AE": "United Arab Emirates",
 "QA": "Qatar", "KW": "Kuwait", "JO": "Jordan", "LB": "Lebanon", "EG": "Egypt", "MA": "Morocco", "TN": "Tunisia",
 "DZ": "Algeria", "NG": "Nigeria", "GH": "Ghana", "KE": "Kenya", "ET": "Ethiopia", "UG": "Uganda", "TZ": "Tanzania",
 "ZA": "South Africa", "ZW": "Zimbabwe", "CM": "Cameroon", "SD": "Sudan", "IN": "India", "PK": "Pakistan",
 "BD": "Bangladesh", "LK": "Sri Lanka", "NP": "Nepal", "CN": "China", "HK": "Hong Kong", "TW": "Taiwan", "MO": "Macao",
 "JP": "Japan", "KR": "South Korea", "SG": "Singapore", "MY": "Malaysia", "TH": "Thailand", "VN": "Vietnam",
 "ID": "Indonesia", "PH": "Philippines", "NZ": "New Zealand", "MX": "Mexico", "BR": "Brazil", "AR": "Argentina",
 "CL": "Chile", "CO": "Colombia", "PE": "Peru", "VE": "Venezuela", "UY": "Uruguay", "EC": "Ecuador", "CU": "Cuba",
 "PR": "Puerto Rico", "KZ": "Kazakhstan", "GE": "Georgia", "AM": "Armenia", "AZ": "Azerbaijan", "MK": "North Macedonia",
 "AL": "Albania", "ME": "Montenegro", "MD": "Moldova", "OM": "Oman", "BH": "Bahrain", "SY": "Syria", "YE": "Yemen",
 "LY": "Libya", "PS": "Palestine", "AF": "Afghanistan", "MN": "Mongolia", "KH": "Cambodia", "MM": "Myanmar",
 "FJ": "Fiji", "PG": "Papua New Guinea", "JM": "Jamaica", "TT": "Trinidad and Tobago", "CR": "Costa Rica",
 "PA": "Panama", "GT": "Guatemala", "BO": "Bolivia", "PY": "Paraguay", "SN": "Senegal", "RW": "Rwanda", "MW": "Malawi",
 "ZM": "Zambia", "MZ": "Mozambique", "BW": "Botswana", "NA": "Namibia", "GL": "Greenland", "FO": "Faroe Islands",
 "LI": "Liechtenstein", "MC": "Monaco", "AD": "Andorra", "SM": "San Marino", "BN": "Brunei", "MV": "Maldives",
}

# Extra spellings, regions and big cities -> code. Matched case-insensitively as whole words.
ALIASES = {
 "US": ["USA", "U.S.A.", "U.S.A", "U.S.", "United States of America", "America",
        # states (full names; "Georgia" is left to the country, "Washington" to D.C./state both US)
        "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware", "Florida",
        "Hawaii", "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland",
        "Massachusetts", "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
        "New Hampshire", "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", "Oklahoma",
        "Oregon", "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah",
        "Vermont", "Virginia", "West Virginia", "Washington", "Wisconsin", "Wyoming", "District of Columbia",
        "Boston", "Chicago", "Los Angeles", "San Francisco", "Seattle", "Atlanta", "Miami", "Philadelphia",
        "Baltimore", "Bethesda", "Stanford", "Houston", "Denver", "Pittsburgh", "Detroit", "Cleveland", "Newark",
        "Salt Lake City", "Incline Village", "Fort Lauderdale", "Palo Alto", "Ann Arbor", "Rochester, MN",
        "Ithaca", "Nova Southeastern University", "DePaul University", "Harvard", "Columbia University",
        "Cornell University", "Johns Hopkins", "Mayo Clinic", "Centers for Disease Control", "CDC",
        "National Institutes of Health", "NIH", "Stanford University", "Yale", "Emory University", "Wadsworth Center"],
 "GB": ["UK", "U.K.", "U.K", "Great Britain", "Britain", "England", "Scotland", "Wales", "Northern Ireland",
        "London", "Edinburgh", "Glasgow", "Manchester", "Liverpool", "Bristol", "Oxford", "Cambridge, UK",
        "Newcastle upon Tyne", "Newcastle", "Leeds", "Sheffield", "Birmingham, UK", "Nottingham", "Southampton",
        "Cardiff", "Dundee", "Aberdeen", "Belfast", "Norwich", "Exeter", "Brighton", "Leicester", "Coventry",
        "York, UK", "King's College London", "Oxford University", "University of Oxford", "Cambridge University",
        "University of Cambridge", "Imperial College"],
 "AU": ["Australian", "New South Wales", "NSW", "Queensland", "QLD", "Victoria, Australia", "VIC", "South Australia",
        "Western Australia", "Tasmania", "ACT", "Sydney", "Melbourne", "Brisbane", "Adelaide", "Perth", "Hobart",
        "Canberra", "Gold Coast", "Newcastle, NSW", "Griffith University", "Southport"],
 "CA": ["Ontario", "Quebec", "Québec", "British Columbia", "Alberta", "Manitoba", "Saskatchewan", "Nova Scotia",
        "New Brunswick", "Newfoundland", "Toronto", "Montreal", "Montréal", "Vancouver", "Ottawa", "Calgary",
        "Edmonton", "Halifax", "Winnipeg", "McGill", "Dalhousie"],
 "NO": ["Oslo", "Bergen", "Trondheim", "Tromsø", "Tromso", "Stavanger", "Norwegian"],
 "SE": ["Stockholm", "Gothenburg", "Göteborg", "Uppsala", "Lund", "Linköping", "Umeå", "Karolinska"],
 "DK": ["Copenhagen", "Aarhus", "Odense"],
 "FI": ["Helsinki", "Turku", "Tampere", "Oulu"],
 "NL": ["The Netherlands", "Holland", "Amsterdam", "Rotterdam", "Utrecht", "Nijmegen", "Leiden", "Groningen",
        "Maastricht", "Radboud"],
 "BE": ["Brussels", "Bruxelles", "Leuven", "Antwerp", "Antwerpen", "Ghent", "Gent", "Liège", "Belgique"],
 "DE": ["Deutschland", "Berlin", "Munich", "München", "Hamburg", "Heidelberg", "Frankfurt", "Cologne", "Köln",
        "Charité", "Charite", "Freiburg", "Tübingen", "Leipzig", "Dresden", "Bonn", "Mainz", "Würzburg", "Göttingen"],
 "FR": ["Paris", "Lyon", "Marseille", "Toulouse", "Bordeaux", "Lille", "Nice", "Montpellier", "Strasbourg"],
 "ES": ["España", "Madrid", "Barcelona", "Valencia", "Seville", "Sevilla", "Granada", "Bilbao", "Catalonia"],
 "PT": ["Lisbon", "Lisboa", "Porto", "Coimbra"],
 "IT": ["Italia", "Rome", "Roma", "Milan", "Milano", "Naples", "Napoli", "Bologna", "Florence", "Firenze", "Turin", "Torino", "Padua", "Padova"],
 "CH": ["Zurich", "Zürich", "Geneva", "Genève", "Basel", "Bern", "Lausanne"],
 "AT": ["Vienna", "Wien", "Graz", "Innsbruck", "Salzburg"],
 "IE": ["Dublin", "Cork", "Galway", "Republic of Ireland"],
 "CZ": ["Czech Republic", "Prague", "Praha", "Brno"],
 "RU": ["Russian Federation", "Moscow", "St. Petersburg", "Saint Petersburg"],
 "TR": ["Türkiye", "Turkiye", "Istanbul", "Ankara", "Izmir"],
 "IL": ["Tel Aviv", "Jerusalem", "Haifa", "Tel-Aviv"],
 "IR": ["Islamic Republic of Iran", "Tehran"],
 "KR": ["Korea", "Republic of Korea", "Seoul", "Busan", "Daejeon"],
 "CN": ["People's Republic of China", "PR China", "P.R. China", "P. R. China", "Beijing", "Shanghai", "Guangzhou",
        "Wuhan", "Nanjing", "Chengdu", "Hangzhou", "Shenzhen", "Tianjin", "Chongqing", "Harbin", "Changsha", "Xi'an"],
 "HK": ["Hong Kong SAR", "Kowloon"],
 "TW": ["Taipei", "Taichung", "Kaohsiung", "Tainan", "Republic of China"],
 "JP": ["Tokyo", "Osaka", "Kyoto", "Nagoya", "Fukuoka", "Sapporo", "Kobe", "Yokohama", "Sendai", "Hiroshima", "Japanese"],
 "IN": ["New Delhi", "Delhi", "Mumbai", "Bangalore", "Bengaluru", "Chennai", "Kolkata", "Hyderabad"],
 "NZ": ["Auckland", "Wellington", "Christchurch", "Dunedin", "Otago"],
 "ZA": ["Johannesburg", "Cape Town", "Durban", "Pretoria"],
 "BR": ["Brasil", "São Paulo", "Sao Paulo", "Rio de Janeiro"],
 "MX": ["México", "Mexico City"],
 "VN": ["Viet Nam"], "HU": ["Magyarország", "Budapest"], "PL": ["Polska", "Warsaw", "Warszawa", "Krakow", "Kraków"],
 "SK": ["Slovak Republic"], "MK": ["Macedonia"], "PS": ["Gaza", "West Bank"],
}
ALIASES["JP"] += ["JPN", "Japan.", "Kumamoto", "Chiba", "Kawasaki", "Funabashi", "Okayama", "Kagoshima", "Nagasaki",
                  "Niigata", "Kanazawa", "Saitama", "Shizuoka", "Tsukuba", "RIKEN", "Kansai", "Kyushu", "Hokkaido"]
ALIASES["US"] += ["Cincinnati", "Farmington", "Miami Beach", "Gainesville", "Dallas", "San Diego", "Sacramento",
                  "Portland", "Minneapolis", "Nashville", "New Orleans", "St. Louis", "Iowa City", "Charleston"]
ALIASES["GB"] += ["Kent", "Essex", "Cheshire", "Warwickshire", "Shropshire", "Bradford", "Stockport", "Portsmouth",
                  "Salisbury", "Surrey", "Sussex", "Devon", "Cornwall", "Yorkshire", "Lancashire", "Hertfordshire", "NHS"]
ALIASES["CN"] += ["Guizhou", "Guangdong", "Sichuan", "Zhejiang", "Jiangsu", "Shandong", "Henan", "Hubei", "Hunan", "Fujian"]
ALIASES["UA"] = ["Kyiv", "Kiev", "Київ"]
ALIASES["SE"] += ["Huddinge", "Vänersborg", "Malmö"]
ALIASES["US"] += ["St Louis, Mo", "Stony Brook"]
ALIASES["AU"] += ["National Centre for Neuroimmunology and Emerging Diseases"]   # Griffith University

# US state and Canadian/Australian postal abbreviations count only in address form: ", MA 02115" / ", ON M5G"
US_ABBR = ("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND "
           "OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC").split()
CA_ABBR = "ON QC BC AB MB SK NS NB NL PE".split()

_terms = []
for code, name in NAMES.items():
    _terms.append((name, code))
for code, al in ALIASES.items():
    _terms += [(a, code) for a in al]
# case-sensitive short tokens (UK, USA, NSW...) vs case-insensitive names
_terms.sort(key=lambda t: -len(t[0]))


def _rx(t):
    return r"(?<![\w.])" + re.escape(t) + r"(?![\w])"


CS = {t for t, _ in _terms if len(t) <= 4 and t.upper() == t}   # abbreviations: exact case
PAT = re.compile("|".join(f"(?P<t{i}>{_rx(t)})" for i, (t, _) in enumerate(_terms) if t not in CS), re.I)
PAT_CS = re.compile("|".join(f"(?P<t{i}>{_rx(t)})" for i, (t, _) in enumerate(_terms) if t in CS))
ZIP = re.compile(r",\s*(" + "|".join(US_ABBR) + r")\.?\s+\d{5}(-\d{4})?\b")
# ", CT, 06032" or a bare state at the very end: "Cincinnati, OH."
ZIP2 = re.compile(r",\s*(" + "|".join(US_ABBR) + r")(,\s*\d{5}\b|\.?\s*$)")
CAPC = re.compile(r",\s*(" + "|".join(CA_ABBR) + r")\.?\s+[A-Z]\d[A-Z]\s?\d[A-Z]\d\b")
UKPOST = re.compile(r"\b[A-Z]{1,2}\d[A-Z\d]? \d[A-Z]{2}\b")   # "SP5 4DD", "PO1 3LT"
EMAIL = re.compile(r"\S+@\S+|electronic address:.*$", re.I)
# Email domains, used only when nothing else is found
TLD = {"uk": "GB", "au": "AU", "ca": "CA", "no": "NO", "se": "SE", "dk": "DK", "fi": "FI", "nl": "NL", "be": "BE",
       "de": "DE", "fr": "FR", "es": "ES", "it": "IT", "ch": "CH", "at": "AT", "ie": "IE", "jp": "JP", "kr": "KR",
       "cn": "CN", "tw": "TW", "163.com": "CN", "126.com": "CN", "qq.com": "CN", "btinternet.com": "GB",
       "ntlworld.com": "GB", "virgin.net": "GB", "blueyonder.co.uk": "GB", "telus.net": "CA", "hk": "HK", "nz": "NZ", "il": "IL", "br": "BR", "pl": "PL", "edu": "US", "gov": "US"}


def _hits(s):
    out = []
    for m in PAT.finditer(s):
        out.append((m.end(), _terms[int(m.lastgroup[1:])][1]))
    for m in PAT_CS.finditer(s):
        out.append((m.end(), _terms[int(m.lastgroup[1:])][1]))
    for m in ZIP.finditer(s):
        out.append((m.end(), "US"))
    for m in ZIP2.finditer(s):
        out.append((m.end(), "US"))
    for m in CAPC.finditer(s):
        out.append((m.end(), "CA"))
    if not out:   # UK postcodes only when nothing else matched (they look like Canadian codes in part)
        out += [(m.end(), "GB") for m in UKPOST.finditer(s)]
    return out


def _pick(h):
    codes = {c for _, c in h}
    # "Atlanta, Georgia, USA": the US state, not the country Georgia
    if "GE" in codes and "US" in codes:
        h = [x for x in h if x[1] != "GE"]
    return max(h)[1]


def country(aff):
    """Country code for one affiliation string, or None."""
    if not aff:
        return None
    emails = re.findall(r"@([\w.-]+)", aff)
    s = EMAIL.sub("", aff)
    # first affiliation only: PubMed and publishers join several with ";"
    for part in [s.split(";")[0], s]:
        h = _hits(part)
        if h:
            # the country closest to the end of the address; a later region beats an earlier city
            return _pick(h)
    for d in emails:
        d = d.rstrip(".").lower()
        for k in (".".join(d.split(".")[-2:]), d.rsplit(".", 1)[-1]):
            if k in TLD:
                return TLD[k]
    return None
