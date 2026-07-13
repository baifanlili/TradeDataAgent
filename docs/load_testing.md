# 压测方案

## 目标

压测不仅验证 API QPS，还要验证多 Agent 经营分析链路的稳定性、延迟、成本和任务恢复能力：

```text
用户请求 → FastAPI
任务缓冲 → Redis Streams
任务执行 → Python Agent Worker / LangGraph
知识检索 → Milvus
数据计算 → DuckDB / PostgreSQL
阶段事件 → SSE
结果查询 → FastAPI + Redis / PostgreSQL
```

## 压测分层

| 层级 | 目标 | 重点指标 |
|---|---|---|
| FastAPI 入口 | 创建任务、查询状态和 SSE 连接 | QPS、P95/P99、错误率、活跃连接数 |
| Redis 队列 | 削峰与任务恢复 | 队列积压、消费延迟、重试、重复消费 |
| Agent Worker | LangGraph 和工具执行 | 完成时间、失败率、超时率、重试次数 |
| 多 Agent 协同 | Main Agent 和专业 Agent 调度 | 子任务数、并行度、汇总延迟、冲突率 |
| Data Agent 问数 | 指标检索、SQL 和数据结果 | P95、数值准确率、查询失败率 |
| Milvus 检索 | 指标、Schema 和知识检索 | P95、Recall@K、超时率 |
| 数据工具 | DuckDB / PostgreSQL 计算 | 查询延迟、慢查询、资源占用 |
| 模型调用 | LLM 稳定性和成本 | P50/P95、限流率、Token、单任务成本 |
| 结果层 | 状态和报告读取 | 缓存命中率、DB QPS、SSE 丢事件率 |

## 当前 smoke test

当前仓库已有的 k6 脚本只检查健康接口：

```text
loadtest/k6/smoke.js
5 个虚拟用户，持续 30 秒
错误率 < 1%
P95 响应时间 < 500ms
```

当前 Compose 仍包含早期实验服务，代码精简完成后再恢复推荐的一键压测命令。

## 后续脚本

```text
loadtest/k6/submit_task.js       提交经营分析任务
loadtest/k6/poll_task.js         查询任务状态
loadtest/k6/sse_events.js        验证阶段事件和断线恢复
loadtest/k6/mixed_user_flow.js   提交 + 订阅 + 读取报告
loadtest/k6/multi_agent.js       跨角色经营分析任务
loadtest/k6/spike.js             瞬时流量冲击
loadtest/k6/soak.js              长时间稳定性测试
```

## 多 Agent 专项指标

多 Agent 压测不能只统计总耗时，还要记录：

```text
Main Agent 规划和汇总耗时
Main Agent 路由问数、业务 Agent 委托问数的耗时
专业 Agent 数量和实际并行度
每个 Agent 的工具调用次数与 Token
跨 Agent 依赖等待时间
Reviewer 发现的证据缺失和冲突数量
重规划与降级次数
最终报告证据覆盖率
```

这样可以判断瓶颈来自入口、队列、Milvus、数据工具、专业 Agent、模型供应商还是报告汇总，而不是用单个 QPS 数字概括系统能力。
