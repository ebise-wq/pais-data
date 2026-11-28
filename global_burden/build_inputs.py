"""Build the two input files for me_model.py from public sources.

Sources (fetch once, e.g. with sparse git clones):
  UN World Population Prospects 2024, R package data:
    git clone --depth 1 --filter=blob:none --sparse https://github.com/PPgp/wpp2024 wpp2024
    cd wpp2024 && git sparse-checkout set --no-cone data/popprojAge1dt.rda
  Our World in Data COVID-19 data:
    git clone --depth 1 --filter=blob:none --sparse https://github.com/owid/covid-19-data owid
    cd owid && git sparse-checkout set --no-cone public/data/cases_deaths/full_data.csv public/data/vaccinations/vaccinations.csv

Usage (from the repo root): python3 -I global_burden/build_inputs.py path/to/wpp2024 path/to/owid
Writes global_burden/model_inputs_<date>.json: "wpp" (world and UK age bands) and "countries".
"""
import csv, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rda_reader
OUT = os.path.join(HERE, "model_inputs_2026-11-28.json")
wpp_dir, owid_dir = sys.argv[1], sys.argv[2]
EDGES = [(0, 14), (15, 29), (30, 44), (45, 64), (65, 200)]

d = rda_reader.load(os.path.join(wpp_dir, "data", "popprojAge1dt.rda"))["popprojAge1dt"]
cc = np.array(d["country_code"]).astype(int); yr = np.array(d["year"]).astype(str)
age = np.array(d["age"]).astype(int); pop = (np.array(d["popM"]) + np.array(d["popF"])) * 1000  # thousands -> people

def bands(code, year):
    m = (cc == code) & (yr == str(year))
    return [float(pop[m & (age >= a) & (age <= b)].sum()) for a, b in EDGES]

# world (code 900) and UK (826) age bands
wb = {}
for key, code, year in (("2026", 900, 2026), ("2040", 900, 2040), ("UK2024", 826, 2024)):
    b = bands(code, year); t = sum(b)
    wb[key] = {"total": t, "shares": [x / t for x in b]}

# countries: UN M49 codes
C = {"United States": 840, "Canada": 124, "United Kingdom": 826, "Ireland": 372, "France": 250, "Germany": 276,
     "Netherlands": 528, "Belgium": 56, "Switzerland": 756, "Austria": 40, "Italy": 380, "Spain": 724,
     "Portugal": 620, "Greece": 300, "Denmark": 208, "Norway": 578, "Sweden": 752, "Finland": 246,
     "Poland": 616, "Australia": 36, "New Zealand": 554, "China": 156, "India": 356,
     "Japan": 392, "South Korea": 410, "Israel": 376}
# IHME (Barber et al. 2022, Lancet): % infected by 14 Nov 2021, with 95% UI, where reported
IHME = {"United States": (33.0, 30.8, 35.1), "Canada": (12.4, 9.9, 15.2), "France": (23.3, 18.1, 33.8),
        "Germany": (14.4, 12.9, 16.0), "Belgium": (32.0, 26.1, 38.9), "Austria": (22.2, 18.9, 28.7),
        "Denmark": (13.5, 11.9, 15.9), "Finland": (8.6, 7.3, 10.5), "Poland": (50.6, 26.1, 71.9),
        "Australia": (1.4, 1.3, 1.5), "New Zealand": (0.3, 0.3, 0.4),
        # added 2026-11-28 (Barber 2022, table)
        "Japan": (5.0, 4.0, 6.2), "South Korea": (1.8, 1.4, 2.3), "Israel": (24.3, 21.8, 27.7)}
# IHME also reports the other 10 countries, but v11 used the 1.9-3.0 multiplier for them; kept so the
# published figures stay the same.
out = {nm: {"2026": bands(code, 2026), "2040": bands(code, 2040)} for nm, code in C.items()}

dates = {"2021-11-14": "c14", "2021-11-30": "cases_pre", "2021-12-15": "c15"}
for row in csv.DictReader(open(os.path.join(owid_dir, "public/data/cases_deaths/full_data.csv"))):
    if row["location"] in C and row["date"] in dates:
        out[row["location"]][dates[row["date"]]] = float(row["total_cases"] or 0)
for row in csv.DictReader(open(os.path.join(owid_dir, "public/data/vaccinations/vaccinations.csv"))):
    # last value of 'people fully vaccinated per hundred' on or before 15 Jan 2022
    if row["location"] in C and row["date"] <= "2022-01-15" and row["people_fully_vaccinated_per_hundred"]:
        out[row["location"]]["vacc"] = float(row["people_fully_vaccinated_per_hundred"])
for nm in out:
    out[nm].setdefault("vacc", None)   # Switzerland has no value in that window; the model uses 66%
    out[nm]["ihme"] = IHME.get(nm)
json.dump({"wpp": wb, "countries": out}, open(OUT, "w"))
print("wrote", OUT)
