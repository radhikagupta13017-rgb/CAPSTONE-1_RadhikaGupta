"""C1 to C3: backtest, accuracy tables and error band."""
import pandas as pd
from forecast import WEEKLY, SKU, make_forecast

def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100

bt = pd.concat([make_forecast(o).assign(origin=o) for o in (94, 113, 134)])
bt = bt.merge(WEEKLY[["sku_id", "week_no", "weekly_units"]], on=["sku_id", "week_no"])
bt = bt.merge(SKU[["sku_id", "category"]], on="sku_id")
bt["no_uplift_units"] = bt.baseline_units
bt["ape_model"] = ape(bt.weekly_units, bt.forecast_units)
bt["ape_no_uplift"] = ape(bt.weekly_units, bt.no_uplift_units)
bt.to_csv("outputs/backtest.csv", index=False)

cols = ["ape_model", "ape_no_uplift"]
print("C2 overall\n", bt[cols].mean())
print("C2 festive (True) vs normal (False)\n", bt.groupby(bt.festival_label != "")[cols].mean())
print("C2 category\n", bt.groupby("category")[cols].mean())

e = (bt.weekly_units - bt.forecast_units) / bt.forecast_units
mu, s = e.mean(), e.std()
low, high = 1 + mu - 1.96 * s, 1 + mu + 1.96 * s
inside = bt.weekly_units.between(bt.forecast_units * low, bt.forecast_units * high).mean()
print("C3 mu", mu, "s", s)
print("within 1s", ((e - mu).abs() <= s).mean(), "within 2s", ((e - mu).abs() <= 2 * s).mean())
print("inside band", inside)

fc = pd.read_csv("outputs/forecast_next4w.csv")
fc["lower_units"] = fc.forecast_units * low
fc["upper_units"] = fc.forecast_units * high
fc.to_csv("outputs/forecast_next4w.csv", index=False)
