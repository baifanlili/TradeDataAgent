# TradeDataAgent

TradeDataAgent 是一个面向经营数据分析场景的开源 Data Agent 项目。它采用“通用底层 Core + 可插拔业务层 Domain”的架构：底层负责 Agent 编排、指标语义、表结构检索、多表分析、图表报告、Trace 和 Eval；业务层通过不同的指标知识库、表结构说明、SQL 示例、报告模板和示例数据，适配电商零售、B2B 贸易、供应链履约等不同场景。

本项目不是通用 RAG 问答，也不是简单 SQL Agent。TradeDataAgent 的重点是把指标口径、表结构、多表分析工具、图表生成、报告输出、Trace 和 Eval 组合成一个可验证、可扩展的数据分析 Agent 工程底座。

## 核心特性

- 通用 Core：自然语言理解、指标检索、表结构检索、分析计划、工具调用、图表、报告、Trace 和 Eval。
- 业务 Domain：通过 domain 配置加载不同业务的指标、表结构、SQL 示例、报告模板和示例数据。
- 自然语言问数：围绕订单、商品、供应商、采购、库存、物流和广告投放数据提问。
- 指标知识库：按业务域维护 GMV、净收入、毛利率、采购成本、库存周转、物流准时率等口径。
- 多表分析：通过 DuckDB 和 pandas 对多表业务数据进行真实计算。
- Agent 编排：规划 `Retrieve -> Plan -> Analyze -> Validate -> Report` 执行链路。
- 图表与报告：生成趋势图、排行图、异常分析和 Markdown 经营报告。
- Trace：记录检索、计划、SQL、工具调用、图表、报告和异常信息。
- Eval：使用固定问题集评测任务完成率、工具调用成功率和结论准确性。

## 架构定位

```text
TradeDataAgent
├── Core：通用 Data Agent 底座
│   ├── 自然语言理解
│   ├── 指标口径检索
│   ├── 表结构检索
│   ├── 分析计划生成
│   ├── DuckDB / pandas 多表分析
│   ├── 图表生成
│   ├── Markdown 报告生成
│   ├── Trace
│   └── Eval
│
├── Domain A：ecommerce 电商零售
│   ├── GMV
│   ├── 净收入
│   ├── 退款率
│   ├── 广告 ROI
│   ├── 转化率
│   ├── 复购率
│   ├── 客单价
│   └── 物流履约
│
└── Domain B：b2b_trade B2B 贸易供应链
    ├── 采购成本
    ├── 供应商履约
    ├── 库存周转
    ├── 物流准时率
    ├── 工业品毛利
    └── 供应链经营报告
```

用户提问时可以指定业务域：

```text
domain = ecommerce
domain = b2b_trade
```

Agent 会根据 domain 加载对应的指标口径、表结构说明、SQL 示例和报告模板。

## MVP 业务范围

第一版收窄在 5 类分析：

```text
订单销售分析
商品品类分析
采购成本分析
库存周转分析
物流履约分析
```

B2B 贸易供应链 domain 的商品品类建议使用工业品和通用物资：

```text
建筑材料
五金工具
机电设备
劳保用品
办公用品
数码设备
包装耗材
备品备件
```

## 示例问题

电商零售 domain：

```text
最近 12 个月 GMV 和净收入趋势如何？
哪个商品品类销售额最高？
哪个渠道广告 ROI 最差？
哪个品类退款率最高？
本月复购率是否下降？
生成一份本月电商经营分析报告。
```

B2B 贸易供应链 domain：

```text
最近 12 个月 GMV 和净收入趋势如何？
哪个商品品类毛利率最高？
哪个供应商采购金额最高但准时交付率最低？
哪些商品库存周转天数过高？
本月物流履约时效是否变差？
哪个品类退款率最高？
广告 ROI 最差的渠道是什么？
生成一份本月经营分析报告。
```

## 技术栈

当前 MVP 以 Python Agent 底座为主：

```text
Python 3.11+
FastAPI
Streamlit
LangGraph
Pydantic
DuckDB
pandas
PostgreSQL
pgvector
matplotlib
Faker
Docker Compose
pytest
```

面向生产化和面试展示时，推荐演进为异构分布式架构：

```text
Vue3 + TypeScript         前端展示、任务状态、结构化报告和图表
Java Spring Boot          用户、权限、限流、任务管理、结果查询、审计日志
Redis Stream / MQ         异步任务队列、削峰、失败重试、服务解耦
Python FastAPI / Worker   LLM 编排、RAG、工具调用、数据分析、报告生成
PostgreSQL / MySQL        业务数据、任务状态、结构化结果
pgvector / Vector DB      指标、Schema、报告模板和业务知识检索
Docker / K8s              多实例部署、水平扩容和资源隔离
```

核心原则：

- Java 层承接用户请求高并发，负责短请求、鉴权、限流和任务生命周期。
- Python 层承接受控的 Agent 任务并发，负责 LLM、RAG、工具调用和长耗时分析。
- Redis/MQ 作为削峰缓冲，避免瞬时用户请求直接打爆 Agent、模型接口或数据库。
- Vue3 + TypeScript 负责把 Agent 的结构化输出稳定展示为报告、图表、风险项和建议。

推荐生产链路：

```text
Vue3 + TypeScript
  → Java Spring Boot 多实例
  → Redis Stream / RabbitMQ / Kafka
  → Python Agent Worker 多实例
  → DB / Vector DB / LLM
```

## 快速开始

```bash
cd C:\Users\cheng\IdeaProjects\TradeDataAgent
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
python scripts/generate_fake_data.py
uvicorn api.main:app --reload
```

打开 API 健康检查：

```text
http://127.0.0.1:8000/health
```

启动 Streamlit 演示页面：

```bash
streamlit run app/streamlit_app.py
```

## Docker Compose

MVP 支持 Docker Compose 一键部署：

```bash
docker compose up --build
```

默认会启动：

- PostgreSQL + pgvector
- FastAPI 服务
- Redis
- Streamlit 演示页面

访问地址：

```text
FastAPI:   http://127.0.0.1:8000/health
Streamlit: http://127.0.0.1:8501
Postgres:  127.0.0.1:5432
Redis:     127.0.0.1:6379
```

后台启动：

```bash
docker compose up -d --build
```

查看日志：

```bash
docker compose logs -f api
docker compose logs -f streamlit
```

运行基础压测：

```bash
docker compose --profile loadtest run --rm k6
```

当前压测脚本会对 `/health` 做 smoke test。完整压测分层见 [压测方案](docs/load_testing.md)。

停止服务：

```bash
docker compose down
```

如果需要清理本地数据库和 Redis 数据卷：

```bash
docker compose down -v
```

生产化演进后，一键部署目标是扩展为：

```text
Vue3 + TypeScript Web
Java Spring Boot Backend
Python Agent API / Worker
Redis Stream / MQ
PostgreSQL / pgvector
Nginx / API Gateway
```

## 项目结构

```text
TradeDataAgent
├── api                 # FastAPI 接口
├── agent_runtime       # Agent 状态和 LangGraph 编排
├── tools               # Agent 可调用工具
├── knowledge_base      # common + domain 知识库
│   ├── common
│   ├── ecommerce
│   └── b2b_trade
├── retrieval           # BM25 / embedding / rerank 检索层
├── data_engine         # 数据加载、DuckDB、pandas 分析
├── trace               # 执行链路记录
├── eval                # common + domain 评测用例
├── app                 # Streamlit 演示界面
├── web                 # Vue3 + TypeScript 前端，生产化演进方向
├── backend             # Java Spring Boot 业务后端，生产化演进方向
├── scripts             # 数据生成、初始化脚本
├── examples            # domain 示例数据和报告
├── docs                # 项目设计文档
└── tests               # 测试
```

## Roadmap

- v0.1：项目骨架、合成数据、DuckDB 工具、基础报告生成。
- v0.2：指标知识库、表结构知识库、混合检索。
- v0.3：Trace、Eval、固定问题集评测。
- v0.4：多模型配置、报告模板、异步任务。
- v0.5：Vue3 + TypeScript 前端、Java 业务后端、Python Agent Worker 解耦。
- v0.6：MCP-style Tool Server、Qdrant、Langfuse 集成。
- v0.7：多实例部署、Redis/MQ 削峰、任务限流、K8s 水平扩容预留。

## 文档

- [项目方案](docs/project_plan.md)
- [系统架构](docs/architecture.md)
- [压测方案](docs/load_testing.md)
- [业务插件设计](docs/domain_plugin_design.md)
- [数据模型](docs/data_model.md)
- [指标口径](docs/metrics.md)
- [Eval 设计](docs/eval_guide.md)
- [开发路线图](docs/roadmap.md)

## License

Apache-2.0
