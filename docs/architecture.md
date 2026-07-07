# 系统架构

## 总体架构

TradeDataAgent 的核心设计是：

```text
通用底层 Core + 可插拔业务层 Domain
```

Core 负责 Data Agent 的通用能力，Domain 负责提供不同业务场景的指标、表结构、SQL 示例、报告模板和示例数据。

面向生产化和高并发场景时，TradeDataAgent 采用异构服务分布式架构演进：

```text
Vue3 + TypeScript 前端
  → Java Spring Boot 业务后端
  → Kafka / Redpanda 任务队列
  → Python Agent Worker 集群
  → LLM / RAG / 数据分析工具 / PostgreSQL / Milvus
```

这套架构的核心分工是：Java 层承接用户请求高并发，Python 层承接受控的 Agent 任务并发，Kafka/Redpanda 负责削峰、解耦和任务缓冲，Milvus 负责生产级向量检索，PostgreSQL 负责业务数据和任务状态。

## 分层架构

```text
展示层
  Vue3 + TypeScript

API 层
  FastAPI
  Java Spring Boot

Agent 编排层
  LangGraph
  AgentState
  Task Decomposer
  Planner
  Reasoner
  Executor
  Reflector
  Validator
  Reporter
  Multi-Agent Coordinator

记忆层
  Working Memory
  Short-term Memory
  Long-term Memory

工具层
  Tool Registry
  Function Calling
  query_duckdb
  run_pandas_analysis
  search_milvus
  query_postgres
  search_metric_kb
  search_schema_kb
  generate_chart
  generate_report
  validate_result

检索层
  BM25
  Embedding Search
  Rerank

数据分析层
  DuckDB
  pandas
  matplotlib
  openpyxl

存储层
  PostgreSQL
  Milvus
  Redis
  local files

业务域层
  common
  ecommerce
  b2b_trade

质量与观测层
  Trace
  Eval
```

Agent Runtime 的详细设计见 [Agent 框架架构](agent_framework.md)。

## 生产化分布式分层

第一阶段不强制拆成 Spring Cloud 全家桶，而是优先拆成两个后端服务：

```text
tradedataagent-backend
  Java Spring Boot
  用户、权限、鉴权、限流、任务提交、任务状态、结果查询、审计日志

tradedataagent-agent
  Python FastAPI / Worker
  LLM 调用、RAG 检索、工具调用、指标计算、报告生成、结果回写
```

推荐链路：

```text
用户请求
→ Vue3 + TypeScript 前端
→ Nginx / API Gateway
→ Java Spring Boot 多实例
→ 创建任务并返回 taskId
→ Kafka / Redpanda
→ Python Agent Worker 多实例消费任务
→ SSE / WebSocket 推送执行事件
→ 写回任务状态和结构化结果
→ Java 查询结果或 WebSocket 推送
→ 前端结构化展示
```

并发职责划分：

| 并发类型 | 承接位置 | 说明 |
|---|---|---|
| 用户请求高并发 | Java Spring Boot | 登录、鉴权、提交任务、查询状态、查询结果等短请求 |
| Agent 任务并发 | Python Agent Worker | LLM、RAG、工具调用、报告生成等长耗时任务 |
| 削峰缓冲 | Kafka / Redpanda | 避免瞬时流量打爆 Agent、模型接口和数据库 |
| 结果展示并发 | Java + Redis 缓存 | 高频状态查询和结果读取优先走缓存 |
| 静态资源并发 | CDN / Nginx | Vue 构建产物由静态资源层承接 |

这属于异构服务分布式架构，而不是传统 Spring Cloud 微服务架构。后续如果业务复杂度上升，可以再引入 API Gateway、注册发现、配置中心、链路追踪、服务熔断和 K8s 自动扩容。

## 向量检索层

向量检索层采用 Milvus 作为生产级 RAG 基础设施。

```text
local development   Milvus Standalone
production          Milvus Distributed / Milvus Operator on Kubernetes
managed option      Zilliz Cloud
```

Milvus 存储内容：

```text
指标口径 embedding
表结构说明 embedding
SQL 示例 embedding
报告模板 embedding
历史分析报告 embedding
长期记忆摘要 embedding
```

PostgreSQL 继续作为业务主库，保存任务状态、结构化结果、Trace、审计日志和 Milvus 向量记录的 metadata 索引。Milvus 不直接承载业务事务数据。

## Docker 一键部署

MVP 阶段使用 Docker Compose 做一键部署，目标是降低本地开发、集成测试和环境搭建成本：

```text
docker compose up --build
```

当前 Compose 默认启动：

```text
web        Vue3 + TypeScript 前端
backend    Java Spring Boot 业务后端
agent-worker Python Agent Worker 占位执行层
postgres   PostgreSQL 业务主库
milvus     向量检索库
redpanda   Kafka-compatible 消息队列
redis      缓存、限流和短期事件缓冲
api        FastAPI Agent API
k6         可选压测工具，通过 loadtest profile 启动
```

访问入口：

```text
Web console:    http://127.0.0.1:3000
Backend health: http://127.0.0.1:8080/api/health
FastAPI health: http://127.0.0.1:8000/health
Milvus:        127.0.0.1:19531
Redpanda:      127.0.0.1:9092
```

生产化后 Compose 可以继续扩展为完整本地联调环境：

```text
nginx
web                 Vue3 + TypeScript
backend             Java Spring Boot
agent-api           Python FastAPI
agent-worker        Python Agent Worker
kafka / redpanda
redis
postgres
milvus
```

真正面向千万用户规模时，Docker Compose 只作为开发和演示环境；生产部署应迁移到 K8s 或云原生容器平台，通过 Deployment、HPA、ConfigMap、Secret、Ingress、日志采集和监控告警实现弹性扩容与服务治理。

## 压测设计

压测按链路拆分，而不是只看单个接口 QPS：

```text
入口请求压测
→ 任务提交压测
→ 队列积压和消费延迟压测
→ Python Agent Worker 并发压测
→ 结果查询和缓存命中压测
```

MVP 阶段通过 k6 做基础 smoke test：

```text
docker compose --profile loadtest run --rm k6
```

后续 Java 后端和 Python Worker 拆分后，需要分别压测：

| 压测对象 | 指标 |
|---|---|
| Java 入口层 | QPS、P95/P99、错误率、限流命中、CPU、内存 |
| Kafka / Redpanda | 队列积压、消费延迟、重试次数、丢弃任务数 |
| Python Worker | 并发任务数、平均完成时间、失败率、超时率、模型限额 |
| 数据库/缓存 | DB QPS、慢查询、连接池、缓存命中率 |

详细方案见 [压测方案](load_testing.md)。

## 任务生命周期

Agent 任务需要标准化状态，避免长耗时任务阻塞主请求链路：

```text
created → queued → running → success
                         ↘ failed / timeout / canceled
```

任务表建议包含：

```text
task_id
user_id
task_type
domain
status
input_params
result_json
result_summary
error_message
retry_count
created_at
started_at
finished_at
trace_id
```

前端不直接等待 Agent 运行完成，而是通过 `taskId` 轮询或订阅状态变化。Python Worker 根据模型额度、数据库连接池和计算资源设置并发上限，并支持水平扩容。

## 流式输出协议

长耗时 Agent 任务需要把执行过程实时暴露给前端，而不是让用户只看到等待状态。推荐使用 SSE 或 WebSocket 输出阶段事件：

```text
task_created
planning
retrieving
tool_calling
analyzing
validating
reporting
completed
failed
```

事件结构建议：

```json
{
  "taskId": "task-001",
  "event": "tool_calling",
  "stage": "query_duckdb",
  "message": "正在计算最近 12 个月 GMV 趋势",
  "payload": {
    "toolName": "query_duckdb",
    "progress": 0.55
  },
  "createdAt": "2026-07-07T10:00:00Z"
}
```

职责划分：

| 模块 | 职责 |
|---|---|
| Python Worker | 产生 planning、retrieving、tool_calling、reporting 等 Agent 阶段事件 |
| Kafka / Redpanda | 缓冲任务事件和结果事件 |
| Java Backend | 维护任务生命周期，向前端提供 SSE / WebSocket 订阅入口 |
| Vue3 + TypeScript | 使用类型定义渲染进度、日志、结构化报告、图表和风险提示 |

正式产品化界面和流式交互由 Vue3 + TypeScript 承担，保证 Agent 执行过程可观测、结果可解释、交互可扩展。

## 结构化输出协议

Agent 输出需要面向前端展示和后端校验保持结构化：

```text
summary
signals
risks
charts
citations
suggestions
raw_report_markdown
```

Python 侧使用 Pydantic / JSON Schema 约束输出，Java 侧使用 DTO 做入库和接口校验，Vue3 + TypeScript 侧使用 interface/type 进行展示建模。这样可以降低 LLM 非结构化输出对产品界面的影响。

## Domain 加载流程

```text
user question + domain
→ load common knowledge base
→ load domain knowledge base
→ retrieve metric/schema/sql/template context
→ build analysis plan
→ call tools
→ write report with domain template
```

## Agent 节点设计

```text
retrieve_context
  检索指标口径、表结构、SQL 示例和报告模板。

plan_analysis
  输出结构化分析计划，包括需要查询的表、指标、维度、时间范围和工具列表。

run_tools
  调用 DuckDB、pandas 和图表工具，生成结构化分析结果。

validate_result
  校验报告结论是否来自工具结果，检查关键数字和指标口径。

write_report
  生成 Markdown 报告，包含结论、图表、异常分析和口径说明。

save_trace
  保存节点输入输出、工具调用、耗时、异常和结果路径。
```

## Agent State

```text
domain
user_question
dataset_id
retrieved_context
analysis_plan
tool_calls
analysis_result
chart_paths
report_markdown
validation_result
trace_id
```

## 工具调用原则

- 工具参数必须结构化。
- 工具结果必须可序列化。
- SQL 和 pandas 计算逻辑需要记录到 trace。
- 报告中的关键数字必须能回溯到工具结果。
