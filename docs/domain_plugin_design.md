# 业务插件设计

## 1. 设计目标

TradeDataAgent 采用“通用底层 Core + 可插拔业务层 Domain”的架构。Core 只负责 Data Agent 的通用能力，Domain 负责提供业务语义。

这能避免项目被写死成某一个行业 Demo，同时又比泛泛的 RAG / SQL Agent 更有业务深度。

## 2. Core 能力

Core 不关心具体行业，它只处理通用流程：

```text
自然语言理解
指标口径检索
表结构检索
SQL 示例检索
分析计划生成
DuckDB / pandas 多表分析
图表生成
Markdown 报告生成
Trace
Eval
```

## 3. Domain 能力

Domain 通过一组文件提供业务上下文：

```text
knowledge_base/<domain>/metrics.md
knowledge_base/<domain>/schema.md
knowledge_base/<domain>/sql_examples.md
knowledge_base/<domain>/report_templates.md
examples/<domain>/
eval/<domain>/cases.json
```

## 4. 当前内置 Domain

### ecommerce

电商零售业务域，覆盖：

```text
GMV
净收入
退款率
广告 ROI
转化率
复购率
客单价
物流履约
```

### b2b_trade

B2B 贸易供应链业务域，覆盖：

```text
采购成本
供应商履约
库存周转
物流准时率
工业品毛利
供应链经营报告
```

## 5. 运行时选择

用户提问时传入 domain：

```json
{
  "domain": "b2b_trade",
  "question": "哪个供应商采购金额最高但准时交付率最低？"
}
```

Agent 根据 domain 加载对应知识库：

```text
common knowledge base
+ selected domain knowledge base
+ dataset metadata
+ user question
```

## 6. 新增业务域流程

新增一个业务域只需要补齐：

```text
knowledge_base/<new_domain>/metrics.md
knowledge_base/<new_domain>/schema.md
knowledge_base/<new_domain>/sql_examples.md
knowledge_base/<new_domain>/report_templates.md
examples/<new_domain>/
eval/<new_domain>/cases.json
```

如果新业务域需要特殊工具，再在 `tools/` 注册工具；否则默认复用 Core 的 DuckDB、pandas、chart、report、trace 和 eval 能力。

