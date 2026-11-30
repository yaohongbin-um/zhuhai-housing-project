# CISC7204 Semester Project - Final Project Archive

**Team** Class M - Team 05
**Live portfolio website** https://yaohongbin-um.github.io/data-science-portfolio/
**Project** Predicting Residential Housing Prices in Zhuhai: A Data-Analytic and Visualization Study
**Course** CISC7204 Data Science and Data Visualization, 2026/2027 Semester 1
**Submitted** 5 December 2026

## Team members

| Name | Role |
|---|---|
| LIAO RONGJIN | Team Liaison + Data Support |
| CHEONG HOI LAM | Team Reporter |
| YU SIRAN | Project Analyst + Quality Reviewer |
| YAO HONGBIN | Project Developer |
| LI JIAMAN | Team Coordinator + Progress Tracker |
| HUANG HAO | Team Scribe |

Student IDs are deliberately omitted from this public page and are available in the
UMMoodle submission instead.

## Research question

Quoted verbatim from the Team Project Proposal (Section 1, submitted 5 November 2026):

> Among the attributes that are observable in public second-hand housing listings in Zhuhai — district,
> gross floor area, number of bedrooms and bathrooms, floor level, total building floors, building age,
> orientation, decoration condition, and the presence of an elevator — which attributes are associated with
> the listing unit price (RMB per square metre), and how accurately can a regression model fitted on those
> attributes predict the unit price of a listing that the model has not seen before?

Sub-questions (same source):

1. How strongly is each attribute associated with unit price, and do the associations keep their sign and
   approximate magnitude once district is controlled for?
2. How much predictive accuracy is lost when the model is restricted to attributes that a buyer can verify
   before purchase, that is, when text-based and agency-specific fields are excluded?
3. How do district-level context indicators published by the Zhuhai Bureau of Statistics relate to the
   district differences in unit price that the model estimates?

Scope: second-hand residential apartments advertised in Zhuhai, Guangdong Province; commercial property,
new-build pre-sales and rental listings are out of scope. The advertised unit price (RMB per square metre)
is treated as a proxy for market value; the limitation of this proxy is stated in the proposal (Section 3.4)
and in the final report (Section 5.5).

## What is in this archive

```
zhuhai_housing_analysis.ipynb      the full analysis, with outputs already executed
robustness_grouped_cv.py           grouped-CV robustness check added after peer review
README.md                          this file
codebook.md                        field-by-field description of both datasets
requirements.txt                   pinned package versions the archive was re-verified with
data/
  zhuhai_housing_annual_2019_2025.csv   official annual series, 7 records, sourced per record
  data_dictionary_official.csv          field descriptions for the series above
  zhuhai_listings_20261111_final.csv    listing sample, 2,820 records, 18 fields
  data_dictionary_listings.csv          field descriptions for the listing file
  creprice_zh_20261115.csv              independent asking-price index used as a cross-check
  listings_collection_20261111.jsonl    raw collector output, 6,196 records, before cleaning
  estate_details.jsonl                  estate-level facts used to fill building year, 291 estates
figures/
  fig1_official_series.png              volume and implied price, 2019-2025
  fig2_district_medians.png             median asking price by district
  fig3_area_vs_price.png                area against price, with the weak fitted line
  fig4_age_by_district.png              median price by age band, one line per district
```

## Install and rerun

The notebook needs Python 3.11 or newer with four packages; the grouped-CV script adds scikit-learn as a
fifth. All five ship with Anaconda, so no special setup is required.

```
pip install -r requirements.txt
```

`requirements.txt` pins the versions the archive was re-verified against: the notebook was re-executed end to end (25 cells, 0 errors) and the key results are identical to the shipped outputs. It was originally executed under pandas 2.3.3 / numpy 2.3.5 / Python 3.13.9 with the same key results.

Open the notebook and run all cells, or run it from the command line:

```
jupyter nbconvert --to notebook --execute zhuhai_housing_analysis.ipynb --inplace
```

The notebook reads only from `data/` and writes only to `figures/`. It takes about 40 seconds on a laptop.

## Data sources and dates

| Source | What it gave us | Address | Retrieved |
|---|---|---|---|
| Zhuhai Bureau of Statistics, annual statistical communiques | Sales area, sales value, real estate investment, population, disposable income, 2019-2025 | tjj.zhuhai.gov.cn (seven PDF attachments, one per year) | 6 November 2026 |
| Fang.com Zhuhai second-hand listings (房天下) | Listing-level asking prices, floor area, layout, orientation, floor, estate, district | zh.esf.fang.com | 11 November 2026 |
| 58.com Zhuhai second-hand listings (58同城) | Same fields plus building year | zh.58.com | 11 November 2026 |
| Creprice (中国房价行情) | District-level monthly and annual asking-price index | creprice.cn/city/zh.html | 15 November 2026 |

Beike (zh.ke.com) and Anjuke (zhuhai.anjuke.com) were tested on the same day. Both required a login and a
human verification step, so they contributed no records. This is stated in the report as a limitation rather
than worked around.

Each record in the official series carries `source_quote`, `source_url` and `retrieved_date`, so any figure in
the report can be traced back to the sentence in the PDF it came from. Each listing record carries its page
`url`, so any row can be opened on the platform.

## Method

The analysis rests on two datasets. The official series (2019-2025) is rebuilt from the seven annual
statistical communiques, and each record keeps the sentence and address it came from, so every number can be
traced to a source PDF. The listing sample is a single snapshot collected on 11 November 2026 from public
Fang.com and 58.com pages; the cleaning funnel runs from 6,196 raw records to 2,820 analysed listings through
de-duplication, removal of villas and townhouses, field and range checks, and cross-platform merging. All
models are OLS on the listing sample with HC1 robust standard errors: M1 regresses unit price on floor area,
M2 on log area, M3 adds rooms, district, orientation and floor, M4 adds building age, M5 uses log price, and
M6 replaces district with estate fixed effects (estate nests district). Out-of-sample accuracy is measured on a
seeded 80/20 split (seed 20261111) and, after peer review, by 5-fold grouped cross-validation by estate.
District-level statistics enter only district-level comparisons, never individual listings. The notebook
records the full specification ladder, the cross-check against the Creprice index, and a Cairo review of each
figure.

## Main results

- The official series shows floor area sold falling 47.6% from the 2021 peak to 2025, while the implied unit
  price fell 22.3% over the same period. Volume moved about twice as far as price.
- The listing sample holds 2,820 records across all five districts and one to six bedrooms. Median asking price
  is 17,927 CNY per square metre.
- An area-only model explains 7% of the variance in unit price. Adding district, rooms, orientation and floor
  lifts it to 68%. Adding building age lifts it to 71%, and adding estate fixed effects to 88%.
- Out of sample, the preferred specification has an RMSE of 6,316 CNY per square metre against a median test
  price of about 18,000, which is a 26.7% mean absolute percentage error.

## Limitations

- **Asking prices, not transaction prices.** The gap between the advertised and the agreed price cannot be
  measured from public pages.
- **One snapshot in time (11 November 2026).** The listing sample has no time dimension, so the annual series
  carries change over time instead.
- **Two platforms only.** Beike and Anjuke required a login and a captcha on the collection day and
  contributed no records, which may bias the sample towards agencies that post on Fang.com and 58.com.
- **Building age is missing for 583 of 2,820 listings (21%)**, so models that use age run on 2,237 records.
- **No causal claim.** District coefficients capture everything correlated with district - schools, transport,
  new-build supply - and are descriptive price differentials.
- **The planned estate-level map was dropped** because the sample carries no coordinates; the age-by-district
  panel replaces it.
- **The random 80/20 split is about 3.4% optimistic** because near-identical posts of the same estate can
  straddle the split; the grouped result is the honest headline.

## Robustness check added after peer review (30 Nov 2026)

Peer reviewer CUI JUNRUI pointed out that the random 80/20 split lets several near-identical posts of the
same estate straddle the training and test sets, which understates out-of-sample error, and recommended
grouped cross-validation by estate as the primary metric with the random split kept only as a comparison.

`robustness_grouped_cv.py` re-evaluates the M3 specification on exactly the same rows and seed as the
notebook (5-fold GroupKFold on `estate`, 733 groups = 732 estates plus one `unknown` group holding two
records with a missing estate name). Design notes: the design matrix is built once over the full sample so
no fold can meet an unseen category; plain OLS is used because only point predictions matter here. Prepared
with AI assistance, following the project's AI-use declaration. Results:

| Evaluation | RMSE (CNY per m2) | MAPE |
|---|---|---|
| Random 80/20 split (seed 20261111, as in the notebook) | 6,316 | 26.7% |
| Grouped 5-fold CV by estate — pooled | **6,530** | **27.4%** |
| Grouped CV, per-fold range | 6,062 – 7,529 | 25.9% – 28.9% |

The random-split figure reproduces the notebook's out-of-sample check (MAPE identical at 26.7%; the RMSE
differs only by rounding, 6,316 vs the printed 6,315), which verifies that the script evaluates the same
specification. The grouped metric is the honest headline: the random split is about 3.4% optimistic because
of same-estate leakage. Reporting the per-fold spread also fulfils the proposal's success criterion 5.3
("the spread of error across cross-validation folds").

This addendum does not modify the team's executed notebook; merging the grouped metric into the notebook and
report before the 5 December submission is recommended to the team.

**On ecological inference:** as the reviewer further advised, district-level statistics (the official annual
series and the Creprice index) are used only in district-level aggregations (Table 7) and are never attached
to individual listings; the models use district as a listing-level categorical fixed effect estimated from
the listing sample itself. The review confirmed this design and it is now stated explicitly here.

## Reuse and licence

The statistical communiques are public government documents. The listing records were read from public
listing pages for academic use in this course; they are included so that the analysis can be reproduced, and
they should not be redistributed or used commercially.

## AI use

AI tools were used to help plan the collection, write the cleaning code and check the wording of the report and
the deck. All numbers in this archive come from the code in the notebook and were re-run before submission.
The division of work and each member's own contribution are set out in the report, Section 7.
