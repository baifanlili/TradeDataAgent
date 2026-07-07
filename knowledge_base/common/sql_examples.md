# 通用 SQL 示例

## 按月聚合

```sql
SELECT
  date_trunc('month', event_date) AS month,
  SUM(amount) AS total_amount
FROM fact_table
GROUP BY 1
ORDER BY 1;
```

