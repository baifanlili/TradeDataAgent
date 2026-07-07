# 压测方案

## 目标

TradeDataAgent 的压测不是只看单个接口 QPS，而是验证整条 Agent 工程链路是否能在用户量增长时保持稳定：

```text
用户请求高并发 → Java 入口层
任务削峰缓冲 → Kafka / Redpanda
Agent 任务并发 → Python Worker 集群
状态和结果查询 → Java + Redis / DB
```

当前架构已预留 Vue3 + TypeScript 前端、Java 后端、FastAPI Agent API、Python Worker、Redis 和 PostgreSQL。压测先从基础 k6 smoke test 开始，后续再扩展到任务提交、流式输出、队列积压和 Worker 并发等完整业务压测。

## 压测分层

| 层级 | 目标 | 重点指标 |
|---|---|---|
| API 入口层 | 验证 Java / FastAPI 接口吞吐 | QPS、P95/P99、错误率、CPU、内存 |
| 任务提交层 | 验证创建任务和返回 taskId 的能力 | 写入耗时、限流命中、任务创建失败率 |
| 队列层 | 验证削峰能力 | 队列积压、消费延迟、重试次数 |
| Agent Worker 层 | 验证 LLM/RAG/工具调用吞吐 | 任务完成时间、失败率、超时率、模型限额 |
| 结果查询层 | 验证高频轮询和结果读取 | 缓存命中率、DB QPS、慢查询 |

## 本地 smoke 压测

启动服务：

```bash
docker compose up -d --build
```

运行 k6 smoke 压测：

```bash
docker compose --profile loadtest run --rm k6
```

当前脚本位置：

```text
loadtest/k6/smoke.js
```

默认压测内容：

```text
5 个虚拟用户，持续 30 秒，请求 /health
```

默认阈值：

```text
错误率 < 1%
P95 响应时间 < 500ms
```

## 后续业务压测场景

接入 Java 后端和异步任务后，新增以下脚本：

```text
loadtest/k6/submit_task.js       提交 Agent 分析任务
loadtest/k6/poll_task.js         高频查询任务状态
loadtest/k6/mixed_user_flow.js   提交任务 + 查询状态 + 读取结果
loadtest/k6/spike.js             瞬时流量冲击
loadtest/k6/soak.js              长时间稳定性压测
```

推荐阶段目标：

| 阶段 | 目标 |
|---|---|
| smoke | 5-20 VU，确认服务可用 |
| baseline | 100-500 VU，找到单实例基线 |
| stress | 逐步加压到错误率明显上升，确认瓶颈 |
| spike | 瞬时流量冲击，验证限流和队列削峰 |
| soak | 2-8 小时稳定性压测，观察内存、连接池和队列积压 |

## 千万用户口径

千万用户不能直接等同千万并发。压测需要拆成具体口径：

```text
注册用户数
日活用户数
峰值在线用户数
峰值 API QPS
任务提交 QPS
Agent Worker 并发任务数
任务平均完成时间
任务队列最大积压
结果查询 QPS
```

架构目标不是让 Python Agent 直接承接公网高并发，而是：

```text
Java 层扛入口高并发
Kafka/Redpanda 层扛削峰和缓冲
Python Worker 层扛受控任务并发
缓存和数据库层扛状态与结果查询
```

## 设计说明

可以这样描述压测设计：

```text
我把压测拆成入口请求压测、任务队列压测、Agent Worker 并发压测和结果查询压测。Java 层主要看 QPS、P95/P99 和限流效果；队列层看积压和消费延迟；Python Agent 层看任务完成时间、模型调用失败率和超时率。这样可以判断瓶颈是在入口、队列、Worker、模型供应商还是数据库，而不是只用一个 QPS 数字概括系统能力。
```
