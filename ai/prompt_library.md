# Prompt library

## D1: Prompt for the multiplier step

**Task:** Write pandas code for the R2 baseline, the R3 festive ratio and the R4 multiplier.

**Context:**
- weekly_demand(sku_id text, week_no integer, week_start text, is_festive_week integer, festival_label text or null, weekly_units real, price_inr integer)
- sku_master(sku_id text, sku_name text, category text, launch_date text)

**Constraints:**
- Baseline for week W: mean weekly_units of non-festive weeks from W-12 to W-1, only if there are at least 4.
- Ratio for a festive week W: weekly_units divided by the baseline for W.
- Multiplier: mean ratio for each category and festival_label, over qualifying SKUs and festive weeks up to the origin.
- Use nothing after the origin.
- Use only the columns listed.
- List assumptions instead of guessing.

**Format:** Documented functions, then a list of assumptions.

## D3: Reusable entry

**Name:** Festival uplift query check

**Use When:** An AI writes SQL comparing a festival week with normal weeks.

**Inputs:** {sales_table}, {sku_table}, {calendar_table}, {festival_label}, {year}, {base_window}

**Prompt:** Task: for each category, divide units in the {festival_label} week of {year} by the average weekly units of the non-festive weeks in the {base_window} weeks before it. Context: {sales_table}, {sku_table}, {calendar_table}. Constraints: find the week from the calendar, clean the data first, use only the columns listed, list assumptions instead of guessing. Format: one SQL query with CTEs, then the assumptions.

**Check Before Sending:**
- [ ] The festival week number matches the calendar label.
- [ ] Festive weeks are excluded from the base.
- [ ] Duplicate rows are removed.
- [ ] SKU IDs are trimmed and uppercase, and no rows are lost in the join.
- [ ] Entry errors above 1000 are blank.
- [ ] Blank days are not counted as zero.

**Last Updated:** 2027-01-02
