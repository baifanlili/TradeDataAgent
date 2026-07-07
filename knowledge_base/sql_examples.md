# SQL 示例库

## 月度 GMV 和净收入趋势

```sql
SELECT
  date_trunc('month', o.order_date) AS month,
  SUM(o.order_amount) AS gmv,
  SUM(o.order_amount - COALESCE(r.refund_amount, 0) - COALESCE(o.discount_amount, 0)) AS net_revenue
FROM orders o
LEFT JOIN refunds r ON o.order_id = r.order_id
WHERE o.pay_status = 'paid'
GROUP BY 1
ORDER BY 1;
```

## 品类毛利率排行

```sql
SELECT
  c.category_name,
  SUM(oi.item_amount - oi.quantity * p.standard_cost - COALESCE(l.logistics_cost, 0)) AS gross_profit,
  SUM(oi.item_amount) AS revenue,
  SUM(oi.item_amount - oi.quantity * p.standard_cost - COALESCE(l.logistics_cost, 0))
    / NULLIF(SUM(oi.item_amount), 0) AS gross_margin
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
JOIN categories c ON p.category_id = c.category_id
JOIN orders o ON oi.order_id = o.order_id
LEFT JOIN logistics l ON o.order_id = l.order_id
WHERE o.pay_status = 'paid'
GROUP BY 1
ORDER BY gross_margin DESC;
```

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

