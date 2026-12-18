Executive Summary
I want to look at how housing affordability has changed in the biggest U.S. metros since 2015. I'll combine Census income and rent data, Zillow rent data, and BLS job data in Python, then build a Power BI dashboard. The main challenge will be matching metros across the different sources.

Motivation
This topic is personally relevant to me because my girlfriend and I are planning to rent soon, so I want to understand what rent looks like compared to income. Rent is a big part of everyone's budget, and it is going up faster in some cities than others, so I want to see where and why. It also lets me practice joining multiple datasets in Python and showing the results in Power BI.

Data Question
How has housing affordability changed across major U.S. metros since 2015, and what factors are linked to where it got worse?
1.	Which metros are the most rent-burdened right now?
2.	Where has rent grown faster than income since 2015?
3.	Does job growth predict rent growth?
4.	How did 2020–2022 change these trends?
Minimum Viable Product (MVP)
A Power BI dashboard built on data cleaned and joined in Python, with a few visuals that answer my questions (such as a map of rent burden and charts of rent vs. income over time). The exact visuals may change once I see what the data shows. The audience is renters and anyone interested in housing costs.

Data Sources
10.	Census ACS 5-year estimates: median income and rent by metro (Census API) – https://www.census.gov/data/developers/data-sets/acs-5year.html
11.	Zillow Observed Rent Index: monthly rent by metro (CSV download) – https://www.zillow.com/research/data/
12.	BLS Local Area Unemployment Statistics (LAUS): employment and unemployment by metro (file download) – https://download.bls.gov/pub/time.series/la/
Known Issues and Challenges
●	I need a free API key for the Census data. If that takes too long, I can download the files instead.
●	Zillow and Census/BLS name metros differently, so I'll need a lookup table to join them.
●	Income is yearly but rent and jobs are monthly, so I'll roll everything up to yearly.
●	Some metros are missing years of data, so I'll only keep the ones with full coverage.
●	Other cleaning such as fix data types and dates, remove duplicates, and handle missing values.
