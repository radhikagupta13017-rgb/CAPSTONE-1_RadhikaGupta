WITH totals AS (
    SELECT s.category, f.sku_id, s.sku_name, SUM(f.value_inr) AS value_4w
    FROM forecast_next4w f
    JOIN sku_master s ON f.sku_id = s.sku_id
    GROUP BY s.category, f.sku_id, s.sku_name
), ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY value_4w DESC, sku_id) AS rnk,
           SUM(value_4w) OVER (PARTITION BY category) AS category_value
    FROM totals
)
SELECT category, rnk, sku_id, sku_name, ROUND(value_4w, 0) AS value_inr,
       ROUND(100.0 * value_4w / category_value, 1) AS share_pct
FROM ranked
WHERE rnk <= 3
ORDER BY category, rnk;
