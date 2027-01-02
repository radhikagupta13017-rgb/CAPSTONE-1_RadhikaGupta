"""B1, B2 and E3: festive-uplift forecast."""
import os
import pandas as pd

WEEKLY = pd.read_csv("data/weekly_demand.csv")
SKU = pd.read_csv("data/sku_master.csv")
CAL = pd.read_csv("data/calendar.csv")[["week_no", "week_start", "festival_label"]].drop_duplicates()
CAL["festival_label"] = CAL.festival_label.fillna("")
WEEKLY["festival_label"] = WEEKLY.festival_label.fillna("")
WEEKLY = WEEKLY.merge(SKU[["sku_id", "category"]], on="sku_id")

def baseline(week):
    """R2: mean non-festive units in weeks W-12 to W-1, needing at least 4 weeks."""
    w = WEEKLY[WEEKLY.week_no.between(week - 12, week - 1) & (WEEKLY.is_festive_week == 0)]
    g = w.groupby("sku_id").weekly_units.agg(["count", "mean"])
    return g.loc[g["count"] >= 4, "mean"].rename("baseline_units")

def festive_multipliers(origin):
    """R3 and R4: mean festive ratio by category and label, up to the origin."""
    fest = WEEKLY[(WEEKLY.week_no <= origin) & (WEEKLY.is_festive_week == 1)]
    parts = []
    for week, rows in fest.groupby("week_no"):
        r = rows.merge(baseline(week).reset_index(), on="sku_id")
        r["ratio"] = r.weekly_units / r.baseline_units
        parts.append(r)
    ratios = pd.concat(parts)
    return ratios.groupby(["category", "festival_label"]).ratio.mean().rename("multiplier").reset_index()

def make_forecast(origin):
    """R5: forecast weeks origin+1 to origin+4."""
    price = WEEKLY[WEEKLY.week_no <= origin].sort_values("week_no").groupby("sku_id").price_inr.last()
    base = baseline(origin + 1).reset_index()
    base = base.merge(SKU[["sku_id", "category"]], on="sku_id").merge(price.reset_index(), on="sku_id")
    mult = festive_multipliers(origin)
    out = []
    for h in range(1, 5):
        wk = CAL[CAL.week_no == origin + h].iloc[0]
        f = base.assign(week_no=origin + h, week_start=wk.week_start, festival_label=wk.festival_label)
        f = f.merge(mult, on=["category", "festival_label"], how="left")
        if wk.festival_label == "":
            f["multiplier"] = 1.0
        out.append(f)
    f = pd.concat(out, ignore_index=True)
    f["forecast_units"] = f.baseline_units * f.multiplier
    f["value_inr"] = f.forecast_units * f.price_inr
    return f[["sku_id", "week_no", "week_start", "festival_label", "baseline_units",
              "multiplier", "forecast_units", "price_inr", "value_inr"]]

def cold_start():
    """E3 b-d: forecast, reality check and intervals for new SKUs."""
    new = SKU[~SKU.sku_id.isin(baseline(145).index)]
    hist = WEEKLY[WEEKLY.sku_id.isin(new.sku_id) & (WEEKLY.week_no <= 144)]
    stats = hist[hist.is_festive_week == 0].groupby("sku_id").weekly_units.agg(["count", "mean", "std"])
    stats = stats.rename(columns={"count": "n_weeks", "mean": "baseline_units"}).reset_index()
    stats = stats.merge(new[["sku_id", "category"]], on="sku_id")
    mult = festive_multipliers(144)
    price = hist.groupby("sku_id").price_inr.last().reset_index()

    f = stats.merge(CAL[CAL.week_no.between(145, 148)], how="cross").merge(price, on="sku_id")
    f = f.merge(mult, on=["category", "festival_label"], how="left")
    f["multiplier"] = f.multiplier.fillna(1.0)
    f["forecast_units"] = f.baseline_units * f.multiplier
    f["value_inr"] = f.forecast_units * f.price_inr
    f[["sku_id", "week_no", "festival_label", "n_weeks", "baseline_units", "multiplier",
       "forecast_units", "price_inr", "value_inr"]].to_csv("outputs/forecast_cold_start.csv", index=False)

    check = hist[hist.week_no.isin([143, 144])].merge(stats, on=["sku_id", "category"])
    check = check.merge(mult, on=["category", "festival_label"])
    check["predicted"] = check.baseline_units * check.multiplier
    check["ape"] = (check.weekly_units - check.predicted).abs() / check.weekly_units * 100
    print(check[["sku_id", "week_no", "weekly_units", "predicted", "ape"]])

    half = 1.96 * stats["std"] / stats.n_weeks ** 0.5
    print(stats.assign(low=stats.baseline_units - half, high=stats.baseline_units + half))

if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    fc = make_forecast(144)
    fc.to_csv("outputs/forecast_next4w.csv", index=False)
    print(fc.groupby("week_no")[["forecast_units", "value_inr"]].sum())
    print("Cold start:", sorted(set(SKU.sku_id) - set(fc.sku_id)))
    cold_start()
