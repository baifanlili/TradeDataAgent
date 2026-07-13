# TradeDataAgent 项目方案

## 1. 项目定位

TradeDataAgent 是一个以 Python、LangGraph 和 Vue3 为核心的可评测经营数据分析 Agent。项目使用公开数据集和 Faker 合成数据模拟真实业务，重点展示指标语义、多表分析规划、工具调用、结果验证、Trace 和 Eval 的工程闭环。

```text
TradeDataAgent = 通用 Data Agent Core + 可插拔 Domain + 指标语义层 + 多表分析工具 + Trace + Eval
```

```text
产品链路 = Vue3 + TypeScript → FastAPI → Main Agent → Data Agent / 专业 Agent → Main Agent → 用户
```

默认主链路全部采用 Python。Milvus 是正式向量检索组件；Kafka 和 Kubernetes 仅作为未来规模化方案的可选项。

## 2. 核心目标

- 关键数字必须来自数据工具计算，而不是模型生成。
- 指标口径、表结构和 Join Path 可检索、可引用、可追溯。
- LangGraph 负责条件分支、纠错重试和降级，不只是串行函数调用。
- 报告结论必须关联证据数据。
- 使用固定评测集衡量检索、计划、SQL、数据结果、跨 Agent 协作和报告质量。
- 通过 Domain 插件证明 Core 能迁移到不同业务场景。

## 3. 架构原则

```text
Python-first
底层通用，业务可插拔
先完成分析闭环，再扩展基础设施
目标能力与当前实现明确区分
```

Core 负责问题理解、问数路由、Main Agent 调度、检索、计划、工具执行、验证、图表、报告、Trace 和 Eval。

Domain 负责指标定义、Schema、关联关系、SQL 示例、报告模板、示例数据和评测问题。

Vue3 工作台负责任务提交、阶段事件、证据、图表、风险项和结构化报告展示。

## 4. 第一版范围

主 Domain 为 `b2b_trade`，优先完成：

```text
销售趋势
毛利分析
采购成本
供应商履约
库存周转
物流准时率
月度经营报告
```

`ecommerce` 只保留 GMV、退款率、客单价、广告 ROI 等少量指标，用来验证插件机制。

第一版不做多租户、复杂后台、企业报表编辑器、Kafka、Kubernetes 和无约束自治 Agent 网络。

## 5. 多 Agent 角色

```text
Main Agent            唯一外部入口、任务拆解、角色分派、依赖管理和报告汇总
Data Agent            受 Main Agent 或业务 Agent 调用，负责问数、指标、Schema、SQL 与证据数据
Market Agent          市场、渠道、客户和增长机会
Commercial Agent      商务报价、销售与合同履约
Legal Agent           合同条款、合规与法律风险提示
Procurement Agent     采购、供应商、库存与交付风险
Finance Agent         收入、成本、毛利、现金流与应收风险
Reviewer Agent        证据、口径和跨角色冲突复核
```

Data Agent 不直接面向用户。所有请求先经过 Main Agent；业务 Agent 可以在已授权的任务图中调用 Data Agent。Agent 之间传递结构化 `TaskPlan`、`EvidencePackage`、`Finding`、`Risk` 和 `Recommendation`，由 Main Agent 管理依赖和最终输出，Reviewer 负责最终复核。

## 6. 主流程

```text
用户问题
→ 识别直接问数或复杂经营任务
→ Main Agent 将问数子任务交给 Data Agent
→ 检索指标口径和 Schema
→ Main Agent 拆解复杂任务并分派专业 Agent
→ 业务 Agent 按需调用 Data Agent 获取证据数据
→ 选择表与 Join Path
→ 生成并验证分析计划
→ 调用 DuckDB / pandas
→ 校验数字、口径和证据
→ 失败时修正 SQL、扩大检索或重新规划
→ 生成图表和结构化报告
→ 保存 Trace
→ 进入 Eval 统计
→ Main Agent 输出最终答案或经营报告
```

## 7. 分阶段工程化

MVP：

```text
Vue3 + FastAPI + LangGraph + DuckDB + pandas + PostgreSQL + Milvus
```

需要异步任务时增加：

```text
Redis Streams + Python Agent Worker + SSE
```

企业系统可以通过 REST API、Kafka 或 MCP 作为可选适配层接入。

详细里程碑见 [Roadmap](roadmap.md)。
