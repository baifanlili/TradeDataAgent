# 系统架构

## 架构定位

TradeDataAgent 采用 Python-first 架构：

```text
Vue3 + TypeScript
        ↓
FastAPI API / Task Service / SSE
        ↓
LangGraph Main Agent（主 Agent / 指挥 Agent）
        ↓
市场 / 商务 / 法务 / 采购 / 财务 Specialist Agents
        ↓
Metric Retrieval / Schema Retrieval / Planner
        ↓
DuckDB / pandas / Validator / Chart / Reporter
        ↓
PostgreSQL / Milvus / Redis / LLM
```

Core 提供通用 Agent 能力，Domain 提供业务指标、Schema、关联关系、SQL 示例、报告模板、示例数据和评测集。

## 分层设计

```text
展示层
  Vue3 + TypeScript

API 与任务层
  FastAPI
  Task Service
  SSE

Agent 编排层
  LangGraph
  AgentState
  Main Agent
  Data Agent
  Market / Commercial / Legal / Procurement / Finance Agents
  Retriever / Planner / Executor / Validator / Reporter

工具层
  query_duckdb
  run_pandas_analysis
  query_postgres
  generate_chart
  generate_report
  validate_result

检索层
  BM25
  Embedding Search
  Rerank

存储层
  DuckDB / local files
  PostgreSQL
  Milvus
  Redis

业务域层
  common
  b2b_trade
  ecommerce

质量与观测层
  Trace
  Eval
```

## 同步与异步链路

MVP 可以同步执行短任务：

```text
Vue → FastAPI → LangGraph → Data Tools → Structured Result
```

长耗时任务使用 Redis 队列：

```text
Vue
→ FastAPI 创建任务并返回 taskId
→ Redis Streams
→ Python Agent Worker
→ 写回任务状态、Trace 和结果
→ FastAPI 通过 SSE 推送阶段事件
→ Vue 结构化展示
```

第一版不引入 Kafka/Redpanda。只有在 Redis Streams 的吞吐、可靠性或多消费方能力不足，并且有压测证据时才评估迁移。

## 检索与存储

第一版使用 BM25 + Milvus embedding 混合检索：

```text
BM25 recall
Milvus vector recall
metadata filter
rerank
```

PostgreSQL 保存任务、结构化结果、Trace、Eval 结果和检索 metadata；Milvus 保存指标、Schema、SQL 示例、制度、合同条款和历史报告的向量及引用信息；Redis 保存队列、短期状态和流式事件；DuckDB 负责本地多表分析。

## 多 Agent 协同

```text
Main Agent
├── Data Agent
├── Market Agent
├── Commercial Agent
├── Legal Agent
├── Procurement Agent
├── Finance Agent
└── Reviewer Agent
```

FastAPI 只把外部请求交给 Main Agent，Main Agent 是唯一入口和最终出口：

```text
自然语言问数 → Main Agent → Data Agent → Main Agent → 结构化数据答案
跨领域经营问题 → Main Agent → 专业 Agent 执行 DAG → Reviewer → Main Agent → 经营报告
```

Data Agent 负责统一指标语义、Schema、Join Path、SQL、DuckDB/pandas 计算和证据引用。它不直接接收外部请求，由 Main Agent 路由问数任务，也允许业务 Agent 在 Main Agent 授权的任务图中调用。

Main Agent 根据任务依赖构建执行 DAG。业务 Agent 调用 Data Agent 时不要求 Main Agent 同步中转每个数据块，但 LangGraph Runtime 必须把调用、权限、输入、输出和状态变化记录到 Main Agent 所属任务的共享状态与 Trace 中。专业 Agent 不直接共享未验证的自然语言结论，而是交换结构化证据包：

```text
assignment_id / objective / inputs / required_evidence
metrics / tables / queries / citations
findings / risks / recommendations / confidence
```

Reviewer 检查指标口径、时间范围、数字一致性、证据覆盖率和跨角色冲突，再由 Main Agent 生成经营报告。

调用约束：

```text
外部系统只能调用 Main Agent
Main Agent 可以调用全部专业 Agent 和 Data Agent
业务 Agent 可以调用 Data Agent
Data Agent 只返回数据与证据，不反向调度业务 Agent
Reviewer 只复核，不创建无限新任务
所有调用设置深度、次数、超时和 Token 上限
```

## 任务生命周期

```text
created → queued → running → success
                         ↘ failed / timeout / canceled
```

任务记录至少包含：

```text
task_id / domain / task_type / status
input_params / result_json / error_message
retry_count / trace_id
created_at / started_at / finished_at
```

## 流式事件

```text
task_created
retrieving
planning
tool_calling
validating
reporting
completed
failed
```

Python Runtime 产生事件，FastAPI 提供 SSE 订阅，Vue 根据 TypeScript 类型渲染进度、证据、图表和风险提示。

事件示例：

```json
{
  "taskId": "task-001",
  "event": "tool_calling",
  "stage": "query_duckdb",
  "message": "正在计算供应商准时交付率",
  "payload": {"progress": 0.55},
  "createdAt": "2026-07-07T10:00:00Z"
}
```

## LangGraph 条件分支

```text
检索不足 → 扩大检索
指标冲突 → 澄清或采用带说明的默认口径
SQL 失败 → 修正 SQL
数据为空 → 检查时间范围和筛选条件
结果异常 → 重新规划
验证失败 → 补充工具调用
达到重试上限 → 降级输出并说明原因
```

详细设计见 [Agent 框架架构](agent_framework.md)。

## 结构化输出

```text
summary
metrics
tables
evidence
signals
risks
charts
suggestions
raw_report_markdown
```

Python 使用 Pydantic / JSON Schema 校验输出，Vue 使用 TypeScript 类型展示，避免未约束的模型文本直接进入产品界面。

## Docker 与企业集成

目标 MVP 的 Docker Compose 包含 Web、FastAPI、PostgreSQL、Milvus 和 Redis。当前仓库的 Compose 仍有早期全量架构实验服务，代码后续再做精简。

默认主链路全部采用 Python。已有企业系统可以作为外部系统，通过 REST API、Kafka 或 MCP 接入；这属于可选 Enterprise Adapter，不影响 TradeDataAgent 主体。
