# D2: Audit of the AI draft

## Draft query

```sql
WITH wk AS (
    SELECT s.category, c.week_no, SUM(d.units_sold) AS units
    FROM raw_daily_sales d
    INNER JOIN sku_master s ON d.sku_id = s.sku_id
    INNER JOIN calendar c ON d.sale_date = c.date
    GROUP BY s.category, c.week_no
),
base AS (
    SELECT category, AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 83 AND 94
    GROUP BY category
)
SELECT w.category, w.units AS diwali_week_units, ROUND(b.base_units, 0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 95
ORDER BY w.category
```

## Defect 1: Wrong Diwali week

```sql
SELECT DISTINCT week_no, week_start, festival_label FROM calendar WHERE week_no IN (95, 96)
```

| week_no | week_start | festival_label |
|---|---|---|
| 95 | 2024-10-21 | Diwali run-up |
| 96 | 2024-10-28 | Diwali |

Fix: Use week 96 for Diwali and weeks 84 to 95 for the base.

## Defect 2: Festive weeks inside the base

```sql
SELECT DISTINCT week_no, festival_label FROM calendar WHERE week_no BETWEEN 83 AND 94 AND is_festive_week = 1
```

| week_no | festival_label |
|---|---|
| 86 | Raksha Bandhan |
| 88 | Ganesh Chaturthi |
| 92 | Navratri |
| 93 | Navratri |

Fix: Keep only weeks with is_festive_week = 0.

## Defect 3: Duplicate rows counted

```sql
SELECT SUM(extra) AS in_whole_file,
       SUM(CASE WHEN c.week_no BETWEEN 83 AND 96 THEN extra ELSE 0 END) AS in_weeks_83_to_96
FROM (SELECT sale_date, COUNT(*) - 1 AS extra FROM raw_daily_sales
      GROUP BY sale_date, sku_id, units_sold, selling_price) d
JOIN calendar c ON d.sale_date = c.date
```

| in_whole_file | in_weeks_83_to_96 |
|---|---|
| 50 | 1 |

Fix: Use the cleaned data.

## Defect 4: Messy SKU IDs dropped by the join

```sql
SELECT COUNT(*) AS in_whole_file,
       SUM(c.week_no BETWEEN 83 AND 96) AS in_weeks_83_to_96
FROM raw_daily_sales d
JOIN calendar c ON d.sale_date = c.date
WHERE d.sku_id NOT IN (SELECT sku_id FROM sku_master)
```

| in_whole_file | in_weeks_83_to_96 |
|---|---|
| 2149 | 200 |

Fix: Strip spaces and uppercase sku_id.

## Defect 5: Entry errors included

```sql
SELECT COUNT(*) AS in_whole_file,
       SUM(c.week_no BETWEEN 83 AND 96) AS in_weeks_83_to_96
FROM raw_daily_sales d
JOIN calendar c ON d.sale_date = c.date
WHERE d.units_sold > 1000
```

| in_whole_file | in_weeks_83_to_96 |
|---|---|
| 12 | 1 |

Fix: Set values above 1000 to blank.

## Defect 6: Blank days lower the SUM

```sql
SELECT COUNT(*) AS in_whole_file,
       SUM(c.week_no BETWEEN 83 AND 96) AS in_weeks_83_to_96
FROM raw_daily_sales d
JOIN calendar c ON d.sale_date = c.date
WHERE d.units_sold IS NULL
```

| in_whole_file | in_weeks_83_to_96 |
|---|---|
| 242 | 24 |

Fix: Use 7 x AVG for each SKU and week.

## Corrected query

```sql
WITH wk AS (
    SELECT s.category, w.week_no, w.is_festive_week, SUM(w.weekly_units) AS units
    FROM weekly_demand w
    JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT category, AVG(units) AS base_units
    FROM wk
    WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category, ROUND(w.units, 0) AS diwali_week_units, ROUND(b.base_units, 0) AS base_units,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM wk w
JOIN base b ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category
```

## Before and after

| category | draft_uplift | corrected_uplift |
|---|---|---|
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

The values differ mainly because the draft measured the Diwali run-up week instead of Diwali and counted festive weeks in its base; it also used uncleaned rows.
