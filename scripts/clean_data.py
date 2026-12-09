import pandas as pd

acs = pd.read_csv("data/raw/acs_metro_5yr.csv", dtype={"cbsa_code": str})
zillow = pd.read_csv("data/raw/Metro_zori_uc_sfrcondomfr_sm_month.csv")
laus = pd.read_csv("data/raw/laus_metro_monthly.csv", na_values="-", dtype={"cbsa_code": str})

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

short = years_per_metro[years_per_metro < 10].index
missing_years = acs[acs["cbsa_code"].isin(short)].groupby(["cbsa_code", "name"])["year"].agg(["min", "max", "count"])
print(missing_years.to_string())

new_codes = {"17460": "17410", "19380": "19430", "39100": "28880"}
acs["cbsa_code"] = acs["cbsa_code"].replace(new_codes)

years_per_metro = acs.groupby("cbsa_code")["year"].count()
print("Metros still missing years:", (years_per_metro < 10).sum())

zillow = zillow[zillow["RegionType"] == "msa"]
print("Zillow metro rows:", zillow.shape)

id_columns = ["RegionID", "SizeRank", "RegionName", "RegionType", "StateName"]
zillow_monthly = zillow.melt(id_vars=id_columns, var_name="month_end", value_name="zillow_rent")
print("Zillow monthly rows before dropping blanks:", zillow_monthly.shape)

zillow_monthly = zillow_monthly.dropna(subset=["zillow_rent"])
zillow_monthly["year"] = zillow_monthly["month_end"].str[:4].astype(int)
print("Zillow monthly rows:", zillow_monthly.shape)

zillow_yearly = zillow_monthly.groupby(["RegionID", "year"])["zillow_rent"].agg(["mean", "count"]).reset_index()
zillow_yearly = zillow_yearly[zillow_yearly["count"] == 12]
zillow_yearly = zillow_yearly.rename(columns={"mean": "zillow_rent"}).drop(columns="count")
print("Zillow yearly rows:", zillow_yearly.shape)

laus_yearly = laus.groupby(["cbsa_code", "year", "measure"])["value"].mean().unstack().reset_index()
print("BLS yearly rows:", laus_yearly.shape)
print(laus_yearly.head())
