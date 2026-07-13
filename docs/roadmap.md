# Roadmap

路线图按“先证明 Agent 分析能力，再增加工程基础设施”的顺序推进。

## v0.1 B2B 最小分析闭环

- B2B 贸易供应链合成数据。
- 10—20 个固定分析问题。
- DuckDB / pandas 数据工具。
- 固定分析接口和基础 Markdown 报告。

验收：固定问题能返回正确数字、证据数据和基础报告。

## v0.2 LangGraph 与检索验证

- 明确的 `AgentState`。
- BM25 + Milvus 指标、Schema 和 SQL 示例混合检索。
- 分析计划、Join Path 和计划验证。
- SQL 修复、空数据检查、重新检索、重新规划和降级分支。

验收：执行图包含真实条件边，失败场景可以重试或明确降级。

## v0.3 Trace 与 Eval

- 节点输入输出和工具调用 Trace。
- 单表、多表和口径歧义三类固定评测集。
- Metric/Table Recall@K、Join Path、SQL、数值和报告证据评测。
- P50/P95 延迟、Token 和失败率统计。

验收：可以用固定数据比较版本效果，并复盘每个错误结论的来源。

## v0.4 Vue 工作台

- Vue3 + TypeScript 任务界面。
- FastAPI Task Service。
- SSE 阶段事件。
- 图表、证据、风险和结构化报告展示。

验收：用户可以提交问题并观察完整 Agent 执行链路。

## v0.5 多 Agent 经营协同

- Main Agent 作为唯一入口和出口，负责任务拆解、依赖管理和结果汇总。
- Data Agent 接收 Main Agent 或业务 Agent 的内部调用，提供统一问数服务。
- 市场、商务、法务、采购、财务专业 Agent。
- Data Agent 统一执行指标、Schema、Join Path、SQL 和数据工具。
- Reviewer 执行证据、口径、数字一致性和跨角色冲突检查。
- 专业 Agent 使用结构化任务、证据、风险和建议协议。

验收：所有用户请求都经过 Main Agent；问数任务由 Main Agent 路由到 Data Agent；跨部门问题由 Main Agent 调度专业 Agent，业务 Agent 可以调用 Data Agent，并最终产出证据可追溯、冲突已复核的统一经营报告。

## v0.6 异步任务与基础产品能力

- Redis Streams 和 Python Agent Worker。
- 任务恢复、幂等、超时、重试和取消。
- PostgreSQL 持久化。
- 登录、RBAC、配额和审计。

验收：长任务不阻塞 API，请求可恢复、可查询、可追踪。

## v0.7 生态与评测增强

- 固化 Domain 配置、知识、数据和评测接口。
- 增加简化版 `ecommerce` Domain。
- 标准 MCP Server。
- Langfuse 可选集成。
- 模型切换、成本评测和 fallback。
- 插件式工具注册。

## v1.0 可复现开源版本

- 完整演示数据和端到端案例。
- 精简版 Docker Compose。
- 完整文档、自动化测试和演示视频。
- 可复现 Eval 基线结果。

## 非默认扩展

Kafka 和 Kubernetes 只在真实需求及压测证据出现后作为规模化扩展。Milvus 属于默认检索基础设施。
