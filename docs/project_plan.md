# TradeDataAgent 项目方案

## 1. 项目定位

TradeDataAgent 是一个面向经营数据分析场景的开源 Data Agent 项目。项目不包装成某个公司内部系统，而是使用公开数据集和 Faker 合成数据模拟真实业务场景，重点展示 Data Agent 在经营分析、指标解释、工具调用和报告生成中的工程闭环。

一句话定位：

```text
TradeDataAgent = 通用 Data Agent Core + 可插拔业务 Domain + 指标知识库 + 多表分析工具 + Trace + Eval
```

工程化定位：

```text
TradeDataAgent = Vue3 + TypeScript 产品前端 + Java 任务后端 + Python Agent Worker + Kafka/Redpanda 异步链路 + Redis 缓存限流 + Qdrant 向量检索 + SSE/WebSocket 流式输出
```

Agent 能力定位：

```text
TradeDataAgent Agent Runtime = LangGraph 状态机 + 任务分解 + Plan-and-Execute + ReAct Tool Use + 长短期记忆 + 反思重试 + 多 Agent 协作 + Trace/Eval
```

## 2. 为什么这样做

- 开源项目更可信，不依赖真实公司数据。
- 电商零售和 B2B 贸易供应链作为内置业务域，足够具体，避免泛泛的 RAG / ChatBI 示例。
- 多表数据、指标口径、报告生成、Trace 和 Eval 能明显拉开项目深度。
- 业务范围可以逐步扩展，不需要第一版做成大平台。

## 3. 架构原则

```text
底层通用，业务可插拔。
```

Core 负责：

```text
自然语言理解
任务分解
计划生成
状态机决策
工具调用
反思重试
长短期记忆
多 Agent 协作
指标口径检索
表结构检索
DuckDB / pandas 多表分析
图表生成
Markdown 报告生成
Trace
Eval
```

Domain 负责：

```text
指标定义
表结构说明
SQL 示例
报告模板
示例数据
评测问题
```

产品化前端负责：

```text
Vue3 + TypeScript 类型建模
任务提交和状态展示
Agent 阶段事件流式展示
结构化报告和图表展示
风险项、建议和引用来源展示
```

正式交互入口直接使用 Vue3 + TypeScript，突出 Agent 工程化产品界面能力。

## 4. 第一版范围

第一版只做 5 类分析：

```text
订单销售分析
商品品类分析
采购成本分析
库存周转分析
物流履约分析
```

第一版不做：

```text
用户权限
复杂后台管理
多租户
企业级报表编辑器
完整交易系统
复杂供应链计划系统
```

## 5. 主流程

```text
用户问题
→ 检索指标口径和表结构
→ 生成分析计划
→ 调用 DuckDB / pandas 工具
→ 生成图表
→ 校验结论
→ 流式输出 Agent 阶段事件
→ 输出 Markdown 报告
→ 保存 trace
→ 进入 eval 统计
```

## 6. 项目亮点

- 不让模型直接编故事，所有关键数字来自工具计算。
- 指标口径可检索、可引用、可追溯。
- Agent 每一步都有 trace。
- Agent 长耗时任务支持 SSE / WebSocket 流式输出，前端可实时展示 planning、retrieving、tool_calling、analyzing、reporting 等阶段。
- Agent Runtime 支持任务分解、Plan-and-Execute、ReAct 工具调用、长短期记忆、反思重试和轻量多 Agent 协作。
- Vue3 + TypeScript 负责结构化结果展示，体现 Agent 工程化落地能力。
- Eval 用固定问题集验证版本效果。
- 业务数据模型覆盖订单、商品、供应商、采购、库存、物流和广告。
- 通过 domain 插件机制适配电商零售和 B2B 贸易供应链场景。
