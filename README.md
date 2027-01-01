[README.md](https://github.com/user-attachments/files/37085110/README.md)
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
