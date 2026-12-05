import pandas as pd

acs = pd.read_csv("data/raw/acs_metro_5yr.csv")
zillow = pd.read_csv("data/raw/Metro_zori_uc_sfrcondomfr_sm_month.csv")
laus = pd.read_csv("data/raw/laus_metro_monthly.csv", na_values="-")

print("Census:", acs.shape)
print("Zillow:", zillow.shape)
print("BLS:", laus.shape)

print(acs.head())
print(acs.dtypes)
print(acs.isna().sum())
print("Census duplicate rows:", acs.duplicated().sum())

number_columns = ["median_household_income", "median_gross_rent", "rent_pct_of_income", "population"]
print(acs[number_columns].min())

print(acs[acs[number_columns].isna().any(axis=1)])

acs = acs[acs["name"].str.endswith("Metro Area")]
print("Census metro rows:", acs.shape)

years_per_metro = acs.groupby("cbsa_code")["year"].count()
print("Metros missing some years:", (years_per_metro < 10).sum())
