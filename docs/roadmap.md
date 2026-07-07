# Roadmap

## v0.1 最小可运行版本

- 项目骨架。
- domain 配置。
- Faker 合成数据。
- DuckDB 查询工具。
- pandas 分析工具。
- matplotlib 图表生成。
- Markdown 报告模板。
- Streamlit 演示页面。

验收标准：

```text
用户可以选择示例数据，输入自然语言问题，得到基础图表和 Markdown 报告。
```

## v0.2 知识库和检索增强

- common / ecommerce / b2b_trade 分域指标知识库。
- 分域表结构知识库。
- 分域 SQL 示例库。
- BM25 检索。
- pgvector embedding 检索。
- Top-K 上下文拼装。

验收标准：

```text
报告中能说明使用了哪些指标口径和字段来源。
```

## v0.3 Trace 和 Eval

- trace 数据结构。
- 节点输入输出记录。
- 工具调用记录。
- Eval cases。
- 批量评测脚本。
- 评测结果统计。

验收标准：

```text
开发者可以复盘 Agent 每一步执行，并用固定问题集比较版本效果。
```

## v0.4 工程化增强

- 多模型配置。
- fallback 机制。
- 报告模板库。
- 异步任务队列。
- 缓存。
- Docker Compose 完整部署。
- 一条命令启动 FastAPI、Streamlit、PostgreSQL/pgvector 和 Redis。
- k6 smoke 压测脚本和 Compose loadtest profile。

验收标准：

```text
Agent 长耗时任务不阻塞 API 请求，任务可以进入队列、查询状态、失败重试并回写结构化结果；本地可以通过 docker compose up --build 一键启动演示环境，并通过 docker compose --profile loadtest run --rm k6 执行基础压测。
```

## v0.5 异构服务拆分

- Vue3 + TypeScript 前端。
- Java Spring Boot 业务后端。
- Python FastAPI / Worker Agent 服务。
- Java 层负责用户、权限、限流、任务提交、状态查询和审计日志。
- Python 层负责 LLM 编排、RAG、工具调用、数据分析和报告生成。
- Redis Stream / RabbitMQ / Kafka 作为任务队列。
- 任务状态标准化：created、queued、running、success、failed、timeout、canceled。
- Agent 输出使用 JSON Schema / Pydantic 约束，前端使用 TypeScript 类型展示。

验收标准：

```text
前端提交分析任务后，Java 后端立即返回 taskId，Python Worker 异步消费任务并写回结果，前端可以轮询或订阅任务进度。
```

## v0.6 高并发与可扩展预留

- Java 后端多实例部署。
- Python Agent Worker 多实例部署。
- Redis/MQ 削峰和消费限速。
- 单用户任务配额和并发限制。
- 热点结果缓存。
- 数据库读写分离预留。
- 统一日志、Trace ID 和基础监控。
- K8s 水平扩容预留。
- Docker Compose 作为开发和演示环境，生产部署迁移到 K8s 或云原生容器平台。
- 完整业务压测脚本：提交任务、查询状态、读取结果、spike test、soak test。

验收标准：

```text
用户请求高并发由 Java 层承接，Agent 任务并发由 Python Worker 集群受控处理，系统可以通过增加实例提升吞吐。
```

## v0.7 生态扩展

- MCP-style Tool Server。
- Qdrant 可选适配。
- Langfuse 可选集成。
- 插件式工具注册。
- 更多示例数据集。
