# ecommerce SQL 示例库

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

## 广告 ROI

```sql
SELECT
  channel,
  SUM(attributed_revenue) AS attributed_revenue,
  SUM(cost) AS ad_cost,
  SUM(attributed_revenue) / NULLIF(SUM(cost), 0) AS roi
FROM ad_spend
GROUP BY 1
ORDER BY roi ASC;
```

