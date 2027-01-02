
# CAPSTONE-1_RadhikaGupta# Zepto SKU-Level Demand Forecast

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

## B2: Four-week forecast (origin week 144)

```
         forecast_units     value_inr
week_no                              
145        17603.729167  6.908891e+06
146        23751.018024  9.592995e+06
147        29851.678185  1.222290e+07
148        16500.801862  6.245979e+06
Cold start: ['SKU031', 'SKU032', 'SKU033']
```

Total for weeks 145 to 148: about 87,707 units, INR 3.50 crore.
Peak: week 147 (Diwali).
Cold-start SKUs left out: SKU031, SKU032, SKU033.

## B3: Top 3 SKUs per category by 4-week value

| Category | Rank | SKU | Name | Value (INR) | Share % |
|---|---|---|---|---|---|
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 1009205 | 30.5 |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 860389 | 26.0 |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 760681 | 23.0 |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 1070670 | 37.1 |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 878183 | 30.4 |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 363876 | 12.6 |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1938768 | 24.5 |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1894293 | 23.9 |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1609152 | 20.3 |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 1119986 | 36.6 |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 591581 | 19.4 |
| Snacks | 3 | SKU018 | Chakli 250g | 475725 | 15.6 |
| Staples | 1 | SKU029 | Sugar 1kg | 3449487 | 28.4 |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 2982038 | 24.6 |
| Staples | 3 | SKU030 | Ghee 500ml | 2794611 | 23.0 |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 1582579 | 27.9 |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 1273620 | 22.5 |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1254076 | 22.1 |

## C2: Accuracy (MAPE, lower is better)

| Group | Model | No uplift |
|---|---|---|
| Overall | 8.81% | 16.22% |
| Festive weeks | 10.39% | 28.17% |
| Non-festive weeks | 7.69% | 7.69% |

Overall: the model's error is 7.41 points lower than the no-uplift forecast.

Festive vs non-festive: the uplift helps in festive weeks, while non-festive results are identical because the multiplier is 1.

| Category | Model | No uplift |
|---|---|---|
| Beverages | 7.93% | 11.05% |
| Diyas & Decor | 10.07% | 20.11% |
| Dry Fruits | 10.10% | 18.59% |
| Snacks | 8.70% | 16.27% |
| Staples | 8.17% | 9.21% |
| Sweets | 7.92% | 22.10% |

By category: the model beats no uplift in all six, with the biggest gain in Sweets and the smallest in Staples.

## C3: Accuracy band

- Mean relative error (μ): 0.019
- Standard deviation (s): 0.111
- Within μ ± 1s: 66.9% (empirical rule: 68%)
- Within μ ± 2s: 96.9% (empirical rule: 95%)
- Band: about 0.801 × forecast to 1.238 × forecast
- Backtest actuals inside the band: 96.7%

Verdict: the errors are close to the empirical rule and the band covered 96.7% of past actuals, though it was built from those same results, so future coverage may be lower.
