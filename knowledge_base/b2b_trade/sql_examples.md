# b2b_trade SQL 示例库

## 供应商准时交付率

```sql
SELECT
  s.supplier_name,
  COUNT(*) AS purchase_order_count,
  SUM(CASE WHEN po.actual_arrival_date <= po.expected_arrival_date THEN 1 ELSE 0 END) AS on_time_count,
  SUM(CASE WHEN po.actual_arrival_date <= po.expected_arrival_date THEN 1 ELSE 0 END)
    / NULLIF(COUNT(*), 0) AS on_time_rate
FROM purchase_orders po
JOIN suppliers s ON po.supplier_id = s.supplier_id
GROUP BY 1
ORDER BY on_time_rate ASC;
```

## 库存周转天数

```sql
SELECT
  p.product_name,
  AVG(i.stock_amount) AS avg_stock_amount,
  SUM(i.outbound_cost) / NULLIF(COUNT(DISTINCT i.snapshot_date), 0) AS daily_outbound_cost,
  AVG(i.stock_amount) / NULLIF(SUM(i.outbound_cost) / NULLIF(COUNT(DISTINCT i.snapshot_date), 0), 0) AS turnover_days
FROM inventory i
JOIN products p ON i.product_id = p.product_id
GROUP BY 1
ORDER BY turnover_days DESC;
```

