# 数据模型

TradeDataAgent 的数据模型按业务域组织。Core 不绑定具体表结构，只要求每个 domain 提供自己的表结构说明、主外键关系、日期字段、金额字段和常用 JOIN 路径。

## ecommerce 核心数据表

```text
orders              订单表
order_items         订单明细表
products            商品表
categories          商品品类表
customers           客户表
refunds             退款表
ad_spend            广告投放表
logistics           物流履约表
```

## b2b_trade 核心数据表

```text
orders              订单表
order_items         订单明细表
products            商品表
categories          商品品类表
customers           客户表
suppliers           供应商表
purchase_orders     采购订单表
inventory           库存表
logistics           物流履约表
refunds             退款表
ad_spend            广告投放表
```

## b2b_trade 商品品类

```text
建筑材料
五金工具
机电设备
劳保用品
办公用品
数码设备
包装耗材
备品备件
```

## 典型字段示例

### orders

```text
order_id
customer_id
order_date
pay_status
order_amount
discount_amount
shipping_fee
channel
region
```

### order_items

```text
order_item_id
order_id
product_id
quantity
unit_price
item_amount
```

### products

```text
product_id
product_name
category_id
supplier_id
standard_cost
list_price
```

### suppliers

```text
supplier_id
supplier_name
city
contact_name
lead_time_days
quality_score
```

### purchase_orders

```text
purchase_order_id
supplier_id
product_id
order_date
expected_arrival_date
actual_arrival_date
purchase_quantity
purchase_amount
status
```

### inventory

```text
inventory_id
product_id
warehouse_name
snapshot_date
stock_quantity
stock_amount
outbound_quantity
outbound_cost
```

### logistics

```text
logistics_id
order_id
carrier
shipped_at
delivered_at
promised_delivery_at
logistics_cost
delivery_status
```

### refunds

```text
refund_id
order_id
refund_date
refund_amount
refund_reason
```

### ad_spend

```text
ad_id
channel
campaign_name
spend_date
cost
attributed_revenue
```
