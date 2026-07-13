# Configuration

TradeDataAgent uses environment variables for runtime configuration. Secrets are never committed to the repository.

## Local setup

Copy the example file:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and set the model provider key:

```text
OPENAI_API_KEY=your_api_key_here
```

`.env` is ignored by Git. Keep real API keys only in local environment variables, secret managers, or deployment platform secrets.

## Core variables

| Variable | Purpose | Default |
|---|---|---|
| `APP_NAME` | Application name | `TradeDataAgent` |
| `APP_ENV` | Runtime environment | `local` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `OPENAI_API_KEY` | LLM provider API key | empty |
| `OPENAI_BASE_URL` | Optional OpenAI-compatible endpoint | empty |
| `DEFAULT_MODEL` | Default chat/completion model | `gpt-4.1-mini` |
| `EMBEDDING_MODEL` | Default embedding model | `text-embedding-3-small` |
| `LLM_TIMEOUT_SECONDS` | LLM call timeout | `60` |
| `LLM_MAX_RETRIES` | LLM retry count | `2` |
| `AGENT_MAX_STEPS` | Maximum Agent state-machine steps | `12` |

## Infrastructure variables

| Variable | Purpose | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string | local PostgreSQL |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `MILVUS_URI` | Milvus endpoint | `http://localhost:19531` |
| `AGENT_TASK_STREAM` | Agent task stream/topic name | `agent:tasks` |
| `AGENT_RESULT_STREAM` | Agent result stream/topic name | `agent:results` |
| `AGENT_EVENT_STREAM` | Agent event stream/topic name | `agent:events` |

## Docker Compose

Docker Compose reads `.env.example` by default for local development. For real keys, prefer creating a local `.env` and overriding sensitive values through the shell or deployment secret manager.

目标 MVP 的 Compose 只包含 Web、FastAPI、Python Worker、PostgreSQL、Milvus 和 Redis。当前 Compose 仍有待后续清理的早期实验服务，因此暂不代表最终部署结构。

Example:

```bash
OPENAI_API_KEY=your_api_key docker compose up --build
```

PowerShell:

```powershell
$env:OPENAI_API_KEY = "your_api_key"
docker compose up --build
```

## Python settings

Python services read configuration through:

```python
from config import get_settings

settings = get_settings()
```

Use `settings.require_llm_key()` only at the point where a real LLM call is required, so health checks and local infrastructure tests can run without an API key.
