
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
