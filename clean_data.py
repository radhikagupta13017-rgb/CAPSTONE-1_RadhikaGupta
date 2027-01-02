"""A1: clean the raw daily sales."""
import pandas as pd

def report(df, step):
    """Print row count, distinct SKU IDs and blank units."""
    print(f"{step}: rows={len(df)}, skus={df.sku_id.nunique()}, blanks={df.units_sold.isna().sum()}")

def apply_rule(df, name, rule):
    """Apply one cleaning rule and report before and after."""
    report(df, f"{name} before")
    df = rule(df)
    report(df, f"{name} after")
    return df

df = pd.read_csv("data/raw_daily_sales.csv")
df = apply_rule(df, "R1 duplicates", lambda d: d.drop_duplicates())
df = apply_rule(df, "R2 sku_id", lambda d: d.assign(sku_id=d.sku_id.str.strip().str.upper()))
df = apply_rule(df, "R3 price", lambda d: d.assign(
    price_inr=d.selling_price.str.replace(r"\D", "", regex=True).astype(int)))
df = apply_rule(df, "R4 outliers", lambda d: d.assign(
    units_sold=d.units_sold.mask(d.units_sold > 1000)))
df = apply_rule(df, "R5 keep blanks", lambda d: d)
df[["sale_date", "sku_id", "units_sold", "price_inr"]].to_csv("data/clean_daily_sales.csv", index=False)
