"""Pull ACS 5-year metro data from the Census API and save it as one CSV.

Variables (ACS 5-year):
  B19013_001E  median household income
  B25064_001E  median gross rent
  B25071_001E  median gross rent as a percentage of household income
  B01003_001E  total population (used to pick the largest metros)

The API key is read from the CENSUS_API_KEY environment variable or from a
local .env file (which is listed in .gitignore, so it is never committed).

Usage:  python scripts/pull_acs.py [first_year] [last_year]
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "data" / "raw" / "acs_metro_5yr.csv"
VARIABLES = {
    "B19013_001E": "median_household_income",
    "B25064_001E": "median_gross_rent",
    "B25071_001E": "rent_pct_of_income",
    "B01003_001E": "population",
}
GEOGRAPHY = "metropolitan statistical area/micropolitan statistical area"


def load_key():
    key = os.environ.get("CENSUS_API_KEY")
    env_file = ROOT / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            if line.startswith("CENSUS_API_KEY="):
                key = line.split("=", 1)[1].strip()
    if not key:
        sys.exit("No CENSUS_API_KEY found (set it in the environment or in .env)")
    return key


def fetch_year(year, key):
    params = {
        "get": "NAME," + ",".join(VARIABLES),
        "for": GEOGRAPHY + ":*",
        "key": key,
    }
    url = f"https://api.census.gov/data/{year}/acs/acs5?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as resp:
        body = resp.read().decode("utf-8")
    if "json" not in resp.headers.get("content-type", ""):
        # the Census API answers HTML ("Invalid Key" / "Missing Key") with a 200
        sys.exit(f"Census API did not return data for {year}. Most likely the API key "
                 "is invalid or not activated yet (click the link in the Census email).")
    data = json.loads(body)
    header, rows = data[0], data[1:]
    return [dict(zip(header, r)) for r in rows]


def main():
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 2015
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 2024
    key = load_key()

    out_rows = []
    for year in range(first, last + 1):
        try:
            rows = fetch_year(year, key)
        except urllib.error.HTTPError as e:
            # print the status only, never the URL (it contains the key)
            print(f"{year}: skipped (HTTP {e.code})")
            continue
        for r in rows:
            rec = {"year": year, "cbsa_code": r[GEOGRAPHY], "name": r["NAME"]}
            for var, col in VARIABLES.items():
                rec[col] = r[var]
            out_rows.append(rec)
        print(f"{year}: {len(rows)} areas")
        time.sleep(0.5)

    if not out_rows:
        sys.exit("No data pulled")
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)
    print(f"Saved {len(out_rows)} rows to {OUT_FILE}")


if __name__ == "__main__":
    main()
