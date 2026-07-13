# TradeDataAgent

TradeDataAgent 是一个以 **Python、LangGraph 和 Vue3** 为核心的可评测经营数据分析 Agent。项目通过“通用 Core + 可插拔 Domain”适配不同业务场景，重点解决指标口径、多表分析、结果校验、证据追溯和效果评测问题。

本项目不是通用 RAG 问答，也不是“用户提问 → LLM 生成 SQL → 执行并返回结果”的简单 SQL Agent。目标执行链路是：

```text
业务问题理解
→ 指标口径与 Schema 检索
→ 分析计划与 Join Path 选择
→ DuckDB / pandas 多表计算
→ 结果验证与失败重试
→ 图表和结构化报告
→ Trace
→ Eval
```

## 当前状态

项目仍处于早期开发阶段。README 中的目标能力不等于已经完成的功能。

### 已完成

- ✅ 项目目录和 Python 包骨架
- ✅ `common`、`b2b_trade`、`ecommerce` Domain 知识库目录
- ✅ 指标、Schema、SQL 示例和报告模板文档骨架
- ✅ FastAPI 健康检查接口
- ✅ Vue3 + TypeScript 工作台原型
- ✅ 基础配置、Docker 和测试骨架

### 开发中

- 🚧 B2B 贸易供应链合成数据与固定分析问题
- 🚧 DuckDB / pandas 数据工具
- 🚧 LangGraph 状态图和条件分支
- 🚧 指标与 Schema 检索
- 🚧 结果验证、Trace 和 Eval
- 🚧 图表和结构化报告

### 规划中

- 📋 FastAPI 任务服务和 SSE 流式事件
- 📋 Redis 异步队列与 Python Agent Worker
- 📋 PostgreSQL 持久化与 Milvus 向量检索
- 📋 登录、RBAC、审计和任务恢复
- 📋 MCP Tool Server、Langfuse 和多模型评测

> 仓库中的 `backend/` 模块和 Redpanda 配置来自早期架构实验，当前代码暂未清理，但它们已经不属于默认技术主线。Milvus 保留为正式向量检索组件。

## 核心价值

- **指标语义层**：明确 GMV、净收入、毛利率、准时交付率等指标的业务口径。
- **Domain 插件机制**：通过配置、知识和模板切换业务域，不修改通用 Core。
- **多表分析规划**：识别事实表、维度表、关联键、Join Path 和时间范围。
- **结果验证**：检查重复计数、口径冲突、空数据、异常值和无证据结论。
- **Trace 与 Eval**：记录执行链路，并用固定评测集比较不同版本。
- **结构化展示**：Vue 工作台展示任务、阶段事件、证据、图表、风险和报告。

## 目标架构

默认采用 Python-first 架构：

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

需要异步执行时扩展为：

```text
Vue3 + TypeScript
        ↓
FastAPI
        ↓
Redis Queue / Redis Streams
        ↓
Python Agent Worker
        ↓
DuckDB / PostgreSQL / Milvus / LLM
        ↓
SSE
```

Kafka 和 Kubernetes 不作为 MVP 默认依赖。现有企业系统未来可通过 REST API、Kafka 或 MCP 接入。

## 多 Agent 经营协同

项目以经营任务为中心组织多 Agent，而不是让多个 Agent 无约束互聊。所有外部请求必须先进入 Main Agent，由它判断是问数任务还是跨领域经营分析：

```text
用户问数 → Main Agent → Data Agent → Main Agent → 数据答案
复杂问题 → Main Agent → 多专业 Agent 协同 → Reviewer → Main Agent → 经营报告
```

```text
Main Agent                 唯一入口，识别目标、拆解任务、分派角色、管理依赖、汇总结果
├── Data Agent             自然语言问数、指标与 Schema 检索、SQL 和数据证据
├── Market Agent           市场趋势、客户、渠道、竞争与增长机会
├── Commercial Agent       商务报价、销售、合同履约与客户经营
├── Legal Agent            合同条款、合规、争议与法律风险提示
├── Procurement Agent      采购价格、供应商、库存与交付风险
├── Finance Agent          收入、成本、毛利、现金流与应收风险
└── Reviewer Agent         口径、证据、数字一致性与跨角色冲突校验
```

协作协议使用结构化任务和结果：

```text
BusinessQuestion
→ TaskPlan
→ AgentAssignment
→ EvidencePackage
→ Finding / Risk / Recommendation
→ CrossAgentReview
→ ManagementReport
```

Data Agent 不直接接收外部请求。问数请求由 Main Agent 路由给 Data Agent；其他业务 Agent 也可以在任务执行中调用 Data Agent，获得统一的指标口径、查询结果和证据引用。所有调用都必须写入 Main Agent 管理的共享状态和 Trace，结果返回调用方，最终响应仍由 Main Agent 输出。

Main Agent 是控制平面，不负责逐字复制每个中间结果。LangGraph Runtime 可以执行已经授权的业务 Agent → Data Agent 调用，但必须满足调用关系可见、权限受控、状态可恢复、结果可追溯，且禁止 Agent 之间无限递归调用。

每个专业 Agent 只能基于授权工具和可追溯证据输出结论。法务 Agent 提供风险识别和条款辅助，不替代正式法律意见；财务 Agent 的关键数字必须由 Data Agent 调用数据工具计算。

## Domain 设计

### 主 Domain：`b2b_trade`

第一版优先深入 B2B 贸易供应链：

```text
销售趋势
毛利分析
采购成本
供应商履约
库存周转
物流准时率
月度经营报告
```

示例问题：

```text
最近 12 个月销售额、净收入和毛利率趋势如何？
哪些供应商采购金额较高，但准时交付率和质量表现较差？
哪个供应商采购价格上涨幅度最大？
哪些商品库存周转天数过高？
哪些客户应收账款逾期风险最高？
哪个区域的订单履约周期最长？
哪些采购订单存在价格异常？
生成一份本月 B2B 经营分析报告。
```

### 示例 Domain：`ecommerce`

电商 Domain 第一版只保留少量指标，用于证明插件机制有效：

```text
GMV
退款率
客单价
广告 ROI
```

目标是证明 Core 不变，仅替换 Domain 配置、指标、Schema、SQL 示例和报告模板即可迁移业务。

## LangGraph 执行图

LangGraph 不只是串行调用几个函数，而是负责保存图状态、条件判断、重试和降级：

```text
START
  ↓
Understand Question
  ↓
Retrieve Metric + Schema
  ↓
Generate Plan
  ↓
Validate Plan
  ├─ 不通过 → 重新检索
  └─ 通过
       ↓
Execute Analysis
       ↓
Validate Result
       ├─ SQL 失败 → 修正 SQL
       ├─ 数据为空 → 检查筛选条件
       ├─ 结果异常 → 重新规划
       └─ 通过
            ↓
Generate Chart
            ↓
Generate Report
            ↓
END
```

核心 `AgentState` 计划包含：

```text
task_id / domain / question
metric_candidates / schema_candidates
selected_metrics / selected_tables
analysis_plan / generated_sql / tool_results
validation_errors / retry_count
charts / report / trace_events
```

超过最大重试次数时，Agent 必须降级输出已验证的信息和明确的失败原因，不能编造结果。

## 端到端分析示例

用户问题：

```text
哪些供应商采购金额较高，但准时交付率和质量表现较差？
```

Agent 需要展示完整证据链：

1. 指标口径

   ```text
   采购金额 = SUM(采购明细.含税金额)
   准时交付率 = 准时到货订单数 / 已完成订单数
   质量合格率 = 合格验收批次 / 总验收批次
   ```

2. 表和关联关系

   ```text
   supplier
     → purchase_order
     → purchase_order_item
     → goods_receipt
     → quality_inspection
   ```

3. 分析计划

   ```text
   计算供应商采购金额
   → 计算准时交付率
   → 计算质量合格率
   → 按金额和履约风险综合排序
   ```

4. 结果验证

   ```text
   检查订单金额是否重复计算
   检查部分到货是否重复计数
   排除取消订单
   确保各指标时间范围一致
   ```

5. 结构化输出

   ```text
   供应商风险表格 / 排行图 / 经营结论 / 证据数据 / 改进建议
   ```

## Eval

固定评测集分为单表问题、多表关联问题、口径歧义或异常数据问题，并保存：

```text
expected_metrics
expected_tables
expected_join_path
expected_result
expected_chart_type
```

| 评测维度 | 指标 |
|---|---|
| 指标检索 | Metric Recall@K、口径选择准确率 |
| Schema 检索 | Table Recall@K、字段召回率 |
| 分析计划 | 必要步骤覆盖率 |
| SQL 生成 | 执行成功率、结果一致率 |
| 多表关联 | Join Path 准确率 |
| 工具调用 | 工具选择准确率、参数正确率 |
| 数据结果 | 数值准确率、排序一致率 |
| 报告 | 结论证据覆盖率、无依据结论比例 |
| 性能 | P50/P95 延迟、Token 消耗 |
| 稳定性 | 重试次数、任务失败率 |

## MVP 技术栈

```text
Python 3.11+
FastAPI
LangGraph
Pydantic
DuckDB
pandas
PostgreSQL
Milvus
Redis
matplotlib
Vue3 + TypeScript
Docker Compose
pytest
```

第一版采用 BM25 + Milvus embedding 混合检索，异步任务优先采用 Redis Streams；先完成真实分析闭环，再考虑引入独立消息队列。

## 快速开始

当前快速开始只用于运行已有 Python API 骨架：

```powershell
cd C:\Users\cheng\IdeaProjects\TradeDataAgent
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
uvicorn api.main:app --reload
```

健康检查：

```text
http://127.0.0.1:8000/health
```

如需调用真实模型，复制 `.env.example` 为 `.env`，并在本地配置模型密钥。不要提交真实密钥。

### 关于当前 Docker Compose

当前 `docker-compose.yml` 仍包含已经退出主线的后端与 Redpanda 实验服务，代码后续再清理。Milvus 服务继续保留，但 Compose 在精简前不作为当前推荐启动方式。

## 项目结构

```text
TradeDataAgent
├── web                 # Vue3 + TypeScript 工作台
├── api                 # FastAPI 接口
├── agent_runtime       # AgentState 和 LangGraph 编排
├── agent_worker        # Python 异步 Worker（开发中）
├── tools               # Agent 工具
├── knowledge_base      # common + Domain 知识库
├── retrieval           # BM25 / embedding / rerank
├── data_engine         # DuckDB / pandas 数据分析
├── trace               # 执行链路记录
├── eval                # 固定评测集与评测逻辑
├── scripts             # 数据生成和初始化脚本
├── examples            # 示例数据与报告
├── docs                # 设计文档
├── tests               # 测试
└── backend             # 早期实验代码，已退出主线，后续清理
```

## Roadmap

- **v0.1**：B2B 合成数据、DuckDB 工具、固定分析接口、基础报告。
- **v0.2**：LangGraph 状态图、Milvus 混合检索、计划与结果验证。
- **v0.3**：Trace、固定评测集、SQL 和结果准确率评测。
- **v0.4**：Vue3 工作台、SSE 流式事件、图表与结构化报告。
- **v0.5**：Main Agent、Data Agent、市场、商务、法务、采购、财务多 Agent 协同与跨角色复核。
- **v0.6**：异步任务、Redis 队列、任务恢复、权限和审计。
- **v0.7**：Domain 插件系统、简化版 ecommerce、标准 MCP Server、Langfuse 和成本评测。
- **v1.0**：完整演示数据、精简版 Docker Compose、文档和演示视频。

## 文档

- [项目方案](docs/project_plan.md)
- [系统架构](docs/architecture.md)
- [Agent 框架架构](docs/agent_framework.md)
- [配置说明](docs/configuration.md)
- [压测方案](docs/load_testing.md)
- [业务插件设计](docs/domain_plugin_design.md)
- [数据模型](docs/data_model.md)
- [指标口径](docs/metrics.md)
- [Eval 设计](docs/eval_guide.md)
- [开发路线图](docs/roadmap.md)

## License

Apache-2.0
