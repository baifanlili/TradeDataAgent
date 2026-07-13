# Agent 框架架构

## 目标

TradeDataAgent 的 Agent 层按生产级 Agent Runtime 设计，而不是简单的 ChatBot 或 SQL Agent。核心目标是让 Agent 在复杂数据分析任务中具备：

```text
规划
记忆
工具调用
反思
状态机决策
多 Agent 协作
可观测 Trace
可评测 Eval
```

## 总体分层

```text
Agent Runtime
├── Task Decomposer           任务分解引擎
├── Planner                   计划生成与 Plan-and-Execute
├── Reasoner                  ReAct / CoT / ToT / ReWOO 推理策略
├── Memory Manager            长短期记忆
├── Tool Registry             Function Calling / Tool Use
├── Executor                  工具执行与结果聚合
├── Reflector                 反思、纠错、重试
├── State Machine             状态机与决策引擎
├── Main Agent                唯一入口、指挥、拆解、调度和汇总
├── Data Agent                自然语言问数和统一数据服务
├── Reporter                  结构化输出与报告生成
├── Trace Recorder            执行链路记录
└── Eval Runner               固定问题集评测
```

## 核心执行链路

```text
user_question
→ classify_task
→ retrieve_context
→ decompose_task
→ build_plan
→ select_agent
→ call_tools
→ observe_result
→ reflect_and_replan
→ validate_result
→ generate_report
→ persist_memory
→ emit_stream_events
```

对应 LangGraph 状态机：

```text
START
  → classify_task
  → retrieve_context
  → decompose_task
  → plan
  → execute
  → reflect
  → validate
  → report
  → END

conditional edges:
  execute → reflect      工具结果不完整或异常
  reflect → plan         需要重规划
  validate → execute     关键数字缺失，需要补充工具调用
  validate → report      校验通过
  any → fail             超时、权限、工具失败达到上限
```

## 任务分解引擎

任务分解引擎负责把自然语言问题拆成可执行子任务。

输入：

```text
用户问题
业务域
数据集
历史上下文
可用工具列表
```

输出：

```json
{
  "taskType": "market_analysis",
  "goal": "分析最近 12 个月 GMV 和净收入趋势",
  "subtasks": [
    {
      "id": "retrieve_metrics",
      "type": "retrieval",
      "description": "检索 GMV 和净收入指标口径"
    },
    {
      "id": "query_sales",
      "type": "tool_call",
      "description": "查询近 12 个月销售数据"
    },
    {
      "id": "analyze_trend",
      "type": "analysis",
      "description": "计算环比、同比和异常月份"
    },
    {
      "id": "write_report",
      "type": "report",
      "description": "生成结构化分析报告"
    }
  ]
}
```

## 规划与决策

规划层支持三类工作流：

| 工作流 | 使用场景 | 说明 |
|---|---|---|
| Plan-and-Execute | 经营分析、报告生成 | 先生成完整计划，再逐步执行 |
| ReAct | 工具调用不确定、需要边观察边决策 | Thought → Action → Observation |
| ReWOO | 可并行检索和工具调用 | 先规划变量，再批量执行工具 |

第一阶段主实现：

```text
Plan-and-Execute + ReAct fallback
```

后续扩展：

```text
ToT 用于多策略比较
ReWOO 用于批量工具调用和并行分析
```

## 长短期记忆系统

记忆分成三层：

| 记忆类型 | 存储 | 用途 |
|---|---|---|
| Working Memory | AgentState | 当前任务的检索结果、计划、工具结果、反思记录 |
| Short-term Memory | Redis | 最近会话、任务进度、流式事件、临时上下文 |
| Long-term Memory | PostgreSQL + Milvus | 历史报告、用户偏好、常用指标、业务知识向量 |

记忆写入原则：

- 只有校验通过的结论进入长期记忆。
- 工具原始结果和关键 SQL 进入 Trace。
- 用户偏好、常用指标和报告摘要进入可检索记忆。
- 临时推理草稿不默认长期保存。

长期记忆检索流程：

```text
user_question
→ embedding
→ Milvus recall
→ metadata filter(domain, user_id, task_type)
→ rerank
→ inject into planning context
```

Milvus 只保存向量和检索 metadata，完整任务状态、报告结果和审计数据仍由 PostgreSQL 持久化。

## Function Calling 与 Tool Use

工具层采用 Tool Registry 管理，所有工具必须有结构化入参、结构化出参和权限声明。

工具分类：

| 工具 | 作用 |
|---|---|
| search_milvus | 检索指标口径、表结构、SQL 示例和历史报告 |
| query_duckdb | 本地多表分析和离线数据计算 |
| query_postgres | 查询任务、历史报告和业务主库 |
| run_pandas_analysis | 复杂统计分析和异常检测 |
| generate_chart | 生成趋势图、排行图、异常图 |
| generate_report | 生成 Markdown / JSON 结构化报告 |
| validate_result | 校验关键数字和结论来源 |

工具调用协议：

```json
{
  "toolName": "query_duckdb",
  "arguments": {
    "datasetId": "b2b_trade_demo",
    "sql": "select month, sum(gmv) as gmv from orders group by month"
  },
  "permission": "read_only",
  "timeoutMs": 10000
}
```

工具结果协议：

```json
{
  "ok": true,
  "summary": "已查询 12 个月 GMV 趋势",
  "data": {},
  "evidence": [
    {
      "source": "duckdb",
      "queryId": "query-001"
    }
  ]
}
```

## 反思机制

Reflector 负责检查执行结果是否满足目标。

反思触发条件：

- 工具调用失败。
- 查询结果为空。
- 报告缺少关键指标。
- 结论没有 evidence。
- 校验阶段发现数字不一致。
- LLM 输出不符合 JSON Schema。

反思动作：

```text
retry_tool
rewrite_query
retrieve_more_context
split_task_again
ask_for_clarification
fallback_model
fail_task
```

反思结果必须进入 Trace，方便复盘。

## 多 Agent 协作

项目采用 Main Agent + Data Agent + Specialist 的经营多 Agent 架构，不引入无约束自治智能体网络。

```text
Main Agent
├── Data Agent          自然语言问数、指标、Schema、SQL 和证据数据
├── Market Agent        市场趋势、客户、渠道、竞争和增长机会
├── Commercial Agent    商务报价、销售、合同履约和客户经营
├── Legal Agent         合同条款、合规、争议和法律风险提示
├── Procurement Agent   采购价格、供应商、库存和交付风险
├── Finance Agent       收入、成本、毛利、现金流和应收风险
└── Reviewer Agent      证据、口径、数字一致性和跨角色冲突校验
```

协作模式：

```text
Main Agent 分配子任务并管理依赖
业务 Agent 按需调用 Data Agent 获取统一数据证据
Specialist 返回结构化 EvidencePackage、Finding、Risk 和 Recommendation
Reviewer 校验关键结果和跨角色冲突
Main Agent 汇总最终报告并作为唯一出口响应用户
```

不让多个 Agent 直接无约束互聊，避免成本失控和结果不可复盘。

Data Agent 支持两种内部调用来源：Main Agent 路由的用户问数任务，以及专业 Agent 委托的数据子任务。它不直接接收外部请求。无论来源如何，都返回统一的指标口径、查询计划、结果和证据引用，并写入 Main Agent 所属任务的共享状态与 Trace。

Main Agent 负责控制而不是承担所有数据传输。专业 Agent 可以通过 Runtime 直接执行已授权的 Data Agent 子任务，避免主 Agent 成为串行性能瓶颈；Runtime 同时负责调用深度、次数、超时、Token、权限和循环检测。

法务 Agent 只提供风险识别和条款辅助，不替代正式法律意见。财务和经营结论中的关键数字必须来自 Data Agent 调用的数据工具。

## 状态机与 AgentState

AgentState 是 LangGraph 中的共享状态。

```text
task_id
user_id
domain
user_question
task_type
retrieved_context
memory_context
decomposed_tasks
analysis_plan
selected_agents
tool_calls
observations
reflection_notes
validation_result
report_json
report_markdown
stream_events
trace_id
retry_count
status
```

状态流转：

```text
created
queued
running
retrieving
planning
tool_calling
reflecting
validating
reporting
success
failed
timeout
canceled
```

## 框架选型

| 框架 | 定位 | 本项目用法 |
|---|---|---|
| LangGraph | 主状态机和 Agent 编排框架 | 主实现 |
| LlamaIndex | 文档索引、RAG pipeline、Node parser | 可选接入 |
| CrewAI | 多角色 Agent 协作范式 | 参考角色设计，不作为第一阶段强依赖 |
| AutoGen | 多 Agent 对话和代码执行协作 | 作为后续实验方向 |

第一阶段主线：

```text
LangGraph + Pydantic + Milvus + Tool Registry
```

后续增强：

```text
LlamaIndex 文档索引
CrewAI 风格多角色协作
AutoGen 风格 reviewer / coder / executor 实验
```

## 流式事件

Agent 每个关键阶段都需要发出事件，由 FastAPI 通过 SSE 推送给 Vue3 前端。

```text
task_created
memory_loaded
context_retrieved
task_decomposed
plan_created
agent_selected
tool_call_started
tool_call_finished
reflection_started
reflection_finished
validation_finished
report_started
report_finished
task_completed
task_failed
```

事件进入 Redis 短期缓冲，FastAPI 通过 SSE 推送给前端。

## 能力边界

```text
Python Agent Runtime 基于 LangGraph 构建任务分解、Plan-and-Execute、工具调用、长短期记忆、反思重试和经营多 Agent 协作流程；通过 Milvus 实现 RAG 检索，通过 Redis Streams 和 Python Worker 实现异步任务执行，通过 FastAPI SSE 向 Vue3 + TypeScript 前端输出阶段事件，并结合 Trace/Eval 保障可观测和可评测。
```
