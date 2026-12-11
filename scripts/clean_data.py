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

def city_state(name):
    city, state = name.rsplit(", ", 1)
    city = city.split("-")[0].split("/")[0]
    state = state.split(" ")[0].split("-")[0]
    return city.lower() + ", " + state

census = acs[acs["year"] == 2024][["cbsa_code", "name"]].copy()
census["match_name"] = census["name"].apply(city_state)
census = census.drop_duplicates("match_name", keep=False)

lookup = zillow[["RegionID", "SizeRank", "RegionName"]].sort_values(["SizeRank", "RegionName"])
lookup["size_position"] = range(1, len(lookup) + 1)
lookup["match_name"] = lookup["RegionName"].apply(city_state)
lookup = lookup.merge(census[["match_name", "cbsa_code"]], on="match_name", how="left")

print("Top 100 without a match:")
print(lookup[(lookup["size_position"] <= 100) & (lookup["cbsa_code"].isna())]["RegionName"])

lookup.loc[lookup["RegionName"] == "Poughkeepsie, NY", "cbsa_code"] = "28880"
print("Top 100 still without a match:", lookup[lookup["size_position"] <= 100]["cbsa_code"].isna().sum())
lookup = lookup.dropna(subset=["cbsa_code"]).drop_duplicates("cbsa_code")

top100 = lookup[lookup["size_position"] <= 100]
years = pd.DataFrame({"year": range(2015, 2025)})
metro_year = top100.merge(years, how="cross")
metro_year = metro_year.merge(acs, on=["cbsa_code", "year"], how="left")
metro_year = metro_year.merge(zillow_yearly, on=["RegionID", "year"], how="left")
metro_year = metro_year.merge(laus_yearly, on=["cbsa_code", "year"], how="left")
metro_year = metro_year.rename(columns={"RegionName": "metro"})
print("Combined:", metro_year.shape)

check_columns = ["median_household_income", "zillow_rent", "employment"]
print(metro_year[check_columns].isna().sum())
print(metro_year[metro_year[check_columns].isna().any(axis=1)][["metro", "year"] + check_columns].to_string())

by_year = metro_year.set_index("cbsa_code")
y2015 = by_year[by_year["year"] == 2015]
y2019 = by_year[by_year["year"] == 2019]
y2022 = by_year[by_year["year"] == 2022]
y2024 = by_year[by_year["year"] == 2024]

summary = y2024[["metro", "rent_pct_of_income"]].copy()
summary["rent_growth"] = (y2024["median_gross_rent"] / y2015["median_gross_rent"] - 1) * 100
summary["income_growth"] = (y2024["median_household_income"] / y2015["median_household_income"] - 1) * 100
summary["rent_minus_income"] = summary["rent_growth"] - summary["income_growth"]
summary["zillow_growth"] = (y2024["zillow_rent"] / y2015["zillow_rent"] - 1) * 100
summary["job_growth"] = (y2024["employment"] / y2015["employment"] - 1) * 100
summary["yearly_2015_2019"] = ((y2019["zillow_rent"] / y2015["zillow_rent"]) ** (1 / 4) - 1) * 100
summary["yearly_2019_2022"] = ((y2022["zillow_rent"] / y2019["zillow_rent"]) ** (1 / 3) - 1) * 100
summary["yearly_2022_2024"] = ((y2024["zillow_rent"] / y2022["zillow_rent"]) ** (1 / 2) - 1) * 100

print("Most rent-burdened metros:")
print(summary.sort_values("rent_pct_of_income", ascending=False)[["metro", "rent_pct_of_income"]].head(10))
print("Metros at 30% of income or more:", (summary["rent_pct_of_income"] >= 30).sum())
print("Metros where rent grew faster than income:", (summary["rent_minus_income"] > 0).sum(), "of", summary["rent_minus_income"].count())
print("Job and rent growth correlation:", round(summary["job_growth"].corr(summary["zillow_growth"]), 2))
print("Typical yearly rent growth:")
print(summary[["yearly_2015_2019", "yearly_2019_2022", "yearly_2022_2024"]].median().round(1))

metro_year = metro_year.drop(columns=["RegionID", "SizeRank", "match_name", "name"])
metro_year.to_csv("data/clean/metro_year.csv", index=False)
summary.to_csv("data/clean/metro_summary.csv")
print("Saved")
