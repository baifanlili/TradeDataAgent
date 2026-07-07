# Eval 设计

## 目标

Eval 用于判断 Agent 是否真正完成了数据分析任务，而不是只生成一段看起来合理的文字。

## 评测维度

```text
task_success              任务是否完成
tool_call_success          工具调用是否成功
analysis_correctness       SQL / pandas 分析逻辑是否正确
chart_generated            图表是否生成
report_groundedness        报告结论是否来自工具结果
metric_definition_used     是否引用了指标口径
latency_ms                 执行耗时
token_cost                 token 成本
failure_reason             失败原因
```

## MVP 评测问题

```text
最近 12 个月 GMV 和净收入趋势如何？
哪个商品品类毛利率最高？
哪个供应商采购金额最高但准时交付率最低？
哪些商品库存周转天数过高？
本月物流履约时效是否变差？
哪个品类退款率最高？
广告 ROI 最差的渠道是什么？
生成一份本月经营分析报告。
```

## 结果输出

```text
case_id
question
status
used_tools
expected_metrics
actual_metrics
chart_paths
report_path
latency_ms
failure_reason
```

