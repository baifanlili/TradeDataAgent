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
  → Redis Stream / MQ 任务队列
  → Python Agent Worker 集群
  → LLM / RAG / 数据分析工具 / 数据库
```

这套架构的核心分工是：Java 层承接用户请求高并发，Python 层承接受控的 Agent 任务并发，Redis/MQ 负责削峰、解耦和任务缓冲。

## 分层架构

```text
展示层
  Streamlit
  Vue3 + TypeScript

API 层
  FastAPI
  Java Spring Boot

Agent 编排层
  LangGraph
  AgentState
  Planner
  Executor
  Validator
  Reporter

工具层
  query_duckdb
  run_pandas_analysis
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
  pgvector
  local files

业务域层
  common
  ecommerce
  b2b_trade

质量与观测层
  Trace
  Eval
```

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
→ Redis Stream / RabbitMQ / Kafka
→ Python Agent Worker 多实例消费任务
→ 写回任务状态和结构化结果
→ Java 查询结果或 WebSocket 推送
→ 前端结构化展示
```

并发职责划分：

| 并发类型 | 承接位置 | 说明 |
|---|---|---|
| 用户请求高并发 | Java Spring Boot | 登录、鉴权、提交任务、查询状态、查询结果等短请求 |
| Agent 任务并发 | Python Agent Worker | LLM、RAG、工具调用、报告生成等长耗时任务 |
| 削峰缓冲 | Redis Stream / MQ | 避免瞬时流量打爆 Agent、模型接口和数据库 |
| 结果展示并发 | Java + Redis 缓存 | 高频状态查询和结果读取优先走缓存 |
| 静态资源并发 | CDN / Nginx | Vue 构建产物由静态资源层承接 |

这属于异构服务分布式架构，而不是传统 Spring Cloud 微服务架构。后续如果业务复杂度上升，可以再引入 API Gateway、注册发现、配置中心、链路追踪、服务熔断和 K8s 自动扩容。

## Docker 一键部署

MVP 阶段使用 Docker Compose 做一键部署，目标是降低本地演示、面试展示和测试环境搭建成本：

```text
docker compose up --build
```

当前 Compose 默认启动：

```text
postgres   PostgreSQL + pgvector
redis      任务队列和缓存预留
api        FastAPI Agent API
streamlit  MVP 演示页面
k6         可选压测工具，通过 loadtest profile 启动
```

访问入口：

```text
FastAPI health: http://127.0.0.1:8000/health
Streamlit demo: http://127.0.0.1:8501
```

生产化后 Compose 可以继续扩展为完整本地联调环境：

```text
nginx
web                 Vue3 + TypeScript
backend             Java Spring Boot
agent-api           Python FastAPI
agent-worker        Python Agent Worker
redis / mq
postgres / pgvector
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
| Redis/MQ | 队列积压、消费延迟、重试次数、丢弃任务数 |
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
