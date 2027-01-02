# CAPSTONE-1_RadhikaGupta
## Zepto SKU-Level Demand Forecast

## Run order
```
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python run_sql.py sql/02_rank_forecast.sql outputs/rank_top3.csv
python run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv
```

## A3: Data-quality log

| A1 rule | Rows affected | Check that proves the fix |
|---|---|---|
| 1. Drop exact duplicates | 50 removed | Rows went from 30374 to 30324 |
| 2. Clean sku_id | 2143 fixed | Distinct SKUs went from 96 to 33 |
| 3. Price text to price_inr | 30324 converted | Converted to whole numbers without error |
| 4. Units above 1000 set blank | 12 blanked | Blanks went from 242 to 254 |
| 5. Other blanks stay blank | 254 blank in total | Blank count unchanged at 254 |

**Blank units_sold**
- Do I need this column? Yes, it is the demand we are forecasting.
- What does a blank mean? Sales were not recorded, or an entry error was removed. It does not mean zero sales.
- Would filling it invent information? Yes. Filling it would create sales figures that were never recorded.

## B2: Four-week forecast
```
forecast_units     value_inr
week_no                              
145        17603.729167  6.908891e+06
146        23751.018024  9.592995e+06
147        29851.678185  1.222290e+07
148        16500.801862  6.245979e+06
Cold start: ['SKU031', 'SKU032', 'SKU033']
```

## B3: Top 3 SKUs per category
| category | rnk | sku_id | sku_name | value_inr | share_pct |
|---|---|---|---|---|---|
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 1009205.0 | 30.5 |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 860389.0 | 26.0 |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 760681.0 | 23.0 |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 1070670.0 | 37.1 |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 878183.0 | 30.4 |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 363876.0 | 12.6 |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1938768.0 | 24.5 |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1894293.0 | 23.9 |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1609152.0 | 20.3 |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 1119986.0 | 36.6 |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 591581.0 | 19.4 |
| Snacks | 3 | SKU018 | Chakli 250g | 475725.0 | 15.6 |
| Staples | 1 | SKU029 | Sugar 1kg | 3449487.0 | 28.4 |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 2982038.0 | 24.6 |
| Staples | 3 | SKU030 | Ghee 500ml | 2794611.0 | 23.0 |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 1582579.0 | 27.9 |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 1273620.0 | 22.5 |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1254076.0 | 22.1 |

## C2: Accuracy (MAPE)

| Group | Model | No uplift |
|---|---|---|
| Overall | 8.81% | 16.22% |
| Festive weeks | 10.39% | 28.17% |
| Non-festive weeks | 7.69% | 7.69% |

Overall, the model's error is 7.41 points lower than no uplift. The gain comes from festive weeks; non-festive results are identical.

| Category | Model | No uplift |
|---|---|---|
| Beverages | 7.93% | 11.05% |
| Diyas & Decor | 10.07% | 20.11% |
| Dry Fruits | 10.10% | 18.59% |
| Snacks | 8.70% | 16.27% |
| Staples | 8.17% | 9.21% |
| Sweets | 7.92% | 22.10% |

The model beats no uplift in all six categories, most in Sweets and least in Staples.

## C3: Accuracy band
Mean relative error 0.019, SD 0.111. Within 1 SD: 66.9% (rule: 68%). Within 2 SD: 96.9% (rule: 95%). Band: 0.801 to 1.238 x forecast. Actuals inside: 96.7%.

Verdict: close to the empirical rule, though coverage was measured on the same results used to build the band.

## E2: Model card
**Forecast:** weekly units and INR for 30 SKUs, weeks 145 to 148 (6 October to 2 November 2025).

**Data:** synthetic daily sales, 2 January 2023 to 5 October 2025 (144 weeks).

**Method:**
1. Clean daily sales.
2. Weekly units = 7 x average recorded day.
3. Baseline = mean of non-festive weeks in the previous 12.
4. Multiplier = mean festive ratio by category and festival.
5. Forecast = baseline x multiplier (1 in normal weeks).

**Accuracy:** MAPE 8.81% (festive 10.39%, non-festive 7.69%; no uplift 16.22%). Relative error mean 0.019, SD 0.111. Band 0.801 to 1.238 x forecast; 96.7% of backtest actuals fell inside.

**Drift risks and re-fit triggers:**
- Demand shift: latest 4 weeks' average APE above 13.2% (1.5 x backtest).
- Bias: latest 4 weeks' mean relative error beyond plus or minus 0.10.
- Festival response change: under 85% of a festival week's actuals inside the band.

**Limitations:**
- The data is synthetic.
- Each festival has only two or three past occurrences.
- No stock-out, promotion or competitor data.
- The band was built and checked on the same backtest.

## E3: Cold-start SKUs (SKU031 to SKU033)
(c) Five of six Navratri predictions were below actual; average APE was 14.7%, against 8.81% in the backtest. The multipliers already include these two weeks for the 30 main SKUs, so the check is not fully independent. Cause of the under-prediction: unknown.

(d) Trust these far less than the 30 main SKUs. Each rests on n = 2 baseline weeks, against 8 for the main SKUs, and none was backtested. Order in small batches and review weekly. With n = 2 a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic.

## Script output

### A1: clean_data.py
```
R1 duplicates before: rows=30374, skus=96, blanks=242
R1 duplicates after: rows=30324, skus=96, blanks=242
R2 sku_id before: rows=30324, skus=96, blanks=242
R2 sku_id after: rows=30324, skus=33, blanks=242
R3 price before: rows=30324, skus=33, blanks=242
R3 price after: rows=30324, skus=33, blanks=242
R4 outliers before: rows=30324, skus=33, blanks=242
R4 outliers after: rows=30324, skus=33, blanks=254
R5 keep blanks before: rows=30324, skus=33, blanks=254
R5 keep blanks after: rows=30324, skus=33, blanks=254
```

### B2 and E3: forecast.py
```
forecast_units     value_inr
week_no                              
145        17603.729167  6.908891e+06
146        23751.018024  9.592995e+06
147        29851.678185  1.222290e+07
148        16500.801862  6.245979e+06
Cold start: ['SKU031', 'SKU032', 'SKU033']
   sku_id  week_no  weekly_units   predicted        ape
0  SKU031      143         886.0  764.776412  13.682121
1  SKU031      144         718.0  764.776412   6.514821
2  SKU032      143         804.0  630.659831  21.559723
3  SKU032      144         791.0  630.659831  20.270565
4  SKU033      143         409.0  337.397661  17.506684
5  SKU033      144         370.0  337.397661   8.811443
   sku_id  n_weeks  baseline_units        std       category     low    high
0  SKU031        2           613.0  59.396970         Sweets  530.68  695.32
1  SKU032        2           505.5  84.145707         Sweets  388.88  622.12
2  SKU033        2           304.5  43.133514  Diyas & Decor  244.72  364.28
```

### C1 to C3: backtest.py
```
C2 overall
 ape_model         8.813493
ape_no_uplift    16.222737
dtype: float64
C2 festive (True) vs normal (False)
                 ape_model  ape_no_uplift
festival_label                          
False            7.686212       7.686212
True            10.391687      28.173871
C2 category
                ape_model  ape_no_uplift
category                               
Beverages       7.925587      11.053745
Diyas & Decor  10.067452      20.108498
Dry Fruits     10.097342      18.593460
Snacks          8.704374      16.273556
Staples         8.165640       9.209673
Sweets          7.920564      22.097489
C3 mu 0.019203439075671153 s 0.11149541506683146
within 1s 0.6694444444444444 within 2s 0.9694444444444444
inside band 0.9666666666666667
```

### E3(a): run_sql.py sql/03_cold_start.sql outputs/cold_start_skus.csv
```
sku_id  n_weeks
SKU031        2
SKU032        2
SKU033        2
```
