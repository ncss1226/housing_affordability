"""Download BLS LAUS metro-area data (flat files) and save a filtered monthly CSV.

BLS blocks anonymous script downloads, so the request must identify a contact.
Set your contact email in the BLS_CONTACT_EMAIL environment variable before
running (it is only sent to BLS in the User-Agent header and is never saved):

    PowerShell:  $env:BLS_CONTACT_EMAIL = "you@example.com"
                 python scripts/pull_laus.py [first_year] [last_year]

Source files: https://download.bls.gov/pub/time.series/la/
  la.area            area code -> area name
  la.data.60.Metro   monthly values for metropolitan areas

Series IDs look like LAUMT<state 2><CBSA 5><zeros>...<measure 2>:
  03 unemployment rate, 04 unemployment, 05 employment, 06 labor force
"""
import csv
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "data" / "raw" / "laus_metro_monthly.csv"
BASE = "https://download.bls.gov/pub/time.series/la/"
MEASURES = {
    "03": "unemployment_rate",
    "04": "unemployment",
    "05": "employment",
    "06": "labor_force",
}


def download(name):
    email = os.environ.get("BLS_CONTACT_EMAIL")
    if not email:
        sys.exit("Set BLS_CONTACT_EMAIL first, e.g.  $env:BLS_CONTACT_EMAIL = 'you@example.com'")
    req = urllib.request.Request(
        BASE + name,
        headers={"User-Agent": f"student-capstone-project {email}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read().decode("latin-1")
    except urllib.error.HTTPError as e:
        sys.exit(f"Could not download {name} (HTTP {e.code})")


def parse_tsv(text):
    lines = text.splitlines()
    header = [h.strip() for h in lines[0].split("\t")]
    for line in lines[1:]:
        if line.strip():
            yield dict(zip(header, (v.strip() for v in line.split("\t"))))


def main():
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 2015
    last = int(sys.argv[2]) if len(sys.argv) > 2 else 2024

    print("Downloading la.area ...")
    areas = {r["area_code"]: r["area_text"] for r in parse_tsv(download("la.area"))}

    print("Downloading la.data.60.Metro (large file, may take a minute) ...")
    rows = []
    for r in parse_tsv(download("la.data.60.Metro")):
        sid = r["series_id"]
        if not sid.startswith("LAU"):
            continue  # keep only not-seasonally-adjusted series; a few metros also have LAS duplicates
        measure = sid[-2:]
        if measure not in MEASURES or not r["period"].startswith("M") or r["period"] == "M13":
            continue  # skip other measures and the annual-average row
        year = int(r["year"])
        if not first <= year <= last:
            continue
        area_code = sid[3:-2]          # e.g. MT4819100000000
        cbsa = area_code[4:9]          # 5-digit CBSA code (after "MT" + 2-digit state)
        rows.append({
            "series_id": sid,
            "cbsa_code": cbsa,
            "area_name": areas.get(area_code, ""),
            "year": year,
            "month": int(r["period"][1:]),
            "measure": MEASURES[measure],
            "value": r["value"],
        })

    if not rows:
        sys.exit("No rows kept. The file layout may differ from what this script expects.")
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Saved {len(rows)} rows to {OUT_FILE}")


if __name__ == "__main__":
    main()
