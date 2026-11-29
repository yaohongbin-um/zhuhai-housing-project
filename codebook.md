# Codebook

Two datasets and two auxiliary files are used in this project. Every field is listed below with its unit,
its allowed range and where the value came from.

---

## 1. `zhuhai_housing_annual_2019_2025.csv`

Seven records, one per year. Built from the annual statistical communiques of the Zhuhai Bureau of Statistics.

| Field | Unit | Meaning | Source and check |
|---|---|---|---|
| `year` | year | Calendar year of the communique | 2019 to 2025 |
| `sales_area_total_10k_m2` | 10,000 m2 | Floor area of new commercial housing sold | Communique sentence, quoted in `source_quote` |
| `sales_area_residential_10k_m2` | 10,000 m2 | Same, residential only | Same sentence, "其中住宅" clause |
| `sales_value_total_100m_cny` | 100 million CNY | Sales value of new commercial housing | Same sentence |
| `sales_value_residential_100m_cny` | 100 million CNY | Same, residential only | Same sentence |
| `real_estate_investment_100m_cny` | 100 million CNY | Real estate development investment in the year | Same communique, investment paragraph |
| `permanent_population_10k` | 10,000 people | Year-end permanent resident population | Missing for 2019 and 2020, where the communique reports it elsewhere |
| `disposable_income_cny` | CNY per capita | Per capita disposable income of residents | Communique, income paragraph |
| `source_quote` | text | The sentence the record was taken from, verbatim | Enables line-by-line checking |
| `implied_price_total_cny_m2` | CNY per m2 | Sales value divided by floor area sold, all housing | Computed: value x 10000 / (area x 10000) |
| `implied_price_residential_cny_m2` | CNY per m2 | Same, residential only | Computed |
| `source_url` | URL | Direct address of the communique PDF | Tested before use |
| `retrieved_date` | date | Day the PDF was read | 2026-11-06 |
| `source_type` | text | Always `zhuhai_statistical_communique` | Provenance tag |

Note on the implied price: it is a ratio of two published aggregates, so it is an average across all units sold
in the year, not the price of any single flat. It mixes location and unit type, which is exactly why the
project also collects listing-level data.

---

## 2. `zhuhai_listings_20261111_final.csv`

2,820 records, 18 fields, one row per listing after cleaning.

| Field | Unit | Meaning | Rules applied |
|---|---|---|---|
| `source` | text | Platform the record came from: `fang` or `58` | Beike and Anjuke produced no records |
| `district` | text | 香洲区 / 金湾区 / 斗门区 / 横琴区 / 高新区 | Taken from the district page the record was read on; missing values filled from the estate breadcrumb (517 records) or the block-level majority vote (114 records) |
| `block` | text | Sub-district, e.g. 新香洲, 三灶 | Fang.com address line, second token |
| `estate` | text | Housing estate name | Listing title or address line; 732 distinct estates |
| `rooms` | count | Number of bedrooms, 1 to 6 | Records above 6 or blank were dropped as parsing noise (96 records) |
| `halls` | count | Number of living rooms | May be blank |
| `area` | m2 | Floor area as advertised | Kept only within 15 to 400 m2 |
| `orientation` | text | Facing, e.g. 南, 南北, 西南 | Missing values kept as blank |
| `floor_pos` | text | 低层 / 中层 / 高层 | Blank for 706 records where the platform did not state it |
| `floors_total` | count | Total floors in the building | Blank when not stated |
| `build_year` | year | Year the building was completed | Platform field where present; otherwise the estate page (291 estates checked) |
| `age` | years | 2026 minus `build_year` | Available for 2,237 of 2,820 records (79%) |
| `total_wan` | 10,000 CNY | Asking total price | Kept only within 5 to 5,000 |
| `unit_price` | CNY per m2 | Asking price per square metre | Kept only within 2,000 and 80,000 |
| `label` | text | Platform tags, e.g. 满二, 近地铁 | Rows tagged as new-build advertising (推荐新房) were removed before this file |
| `addr` | text | Address line as printed on the platform | Kept verbatim, not normalised |
| `title` | text | Listing title written by the agent | Marketing language, not used in any model |
| `url` | URL | Listing page | Also the de-duplication key |

### Cleaning rules, in order

1. De-duplicate on `url`, because paginated results overlap (6,196 rows to 3,452).
2. Remove villas, townhouses and similar (224 rows): titles or tags containing 别墅, 独栋, 双拼, 联排, 叠墅.
3. Remove parsing noise and out-of-range values (101 rows): `rooms` outside 1 to 6, `area` outside 15 to 400 m2,
   `unit_price` outside 2,000 to 80,000 CNY per m2, `total_wan` outside 5 to 5,000.
4. Merge near-duplicate posts across platforms (223 rows): same `estate`, `area` within 1 m2, `total_wan`
   within 1. One row is kept, the other dropped.
5. Drop records that could not be assigned to one of the five Zhuhai districts (9 records, plus 4 records in
   坦洲, which belongs to Zhongshan).

### Known biases

- Asking prices, not transaction prices.
- One collection day, so no time variation.
- Two platforms out of four, so agency coverage is partial.
- Building year missing for 21% of records.

---

## 3. `creprice_zh_20261115.csv`

17 rows of published asking-price index values, used only as an external cross-check.

| Field | Unit | Meaning |
|---|---|---|
| `行政级别` | text | 市 or 区 |
| `区域` | text | Zhuhai, or a district name |
| `统计期` | text | 2026-10, 2026Q3, 2025年, or a month range |
| `挂牌均价_元每平米` | CNY per m2 | Published average asking price |
| `环比_百分比` | percent | Month-on-month change, blank where not published |
| `单价区间下限` / `单价区间上限` | CNY per m2 | Published range |
| `平均总价_万元` | 10,000 CNY | Published average total price |
| `售租比` | ratio | Price to annual rent |
| `样本小区数` / `样本交易套次` | count | Sample size behind the published figure |

Creprice reports an average across all unit types, while this project reports a median over the listings it
could read. The two figures are therefore compared as an order-of-magnitude check, never as a validation test.

---

## 4. Auxiliary raw files

| File | Records | Purpose |
|---|---|---|
| `listings_collection_20261111.jsonl` | 6,196 | Raw collector output before any cleaning. Fields: `source`, `page`, `url`, `title`, `detail`, `addr`, `label`, `price_total_raw`, `price_unit_raw`. Kept so the cleaning funnel in the notebook is reproducible |
| `estate_details.jsonl` | 291 | One record per estate: `estate`, `n` (listings in sample), `url`, `year`, `listed`, `elevator`, `property`, `crumb`. Used to fill `build_year` and to recover the district breadcrumb |
