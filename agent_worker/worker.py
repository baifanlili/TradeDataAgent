"""Redis Stream based Agent worker scaffold.

The Java backend will eventually enqueue Agent tasks into Redis Stream. This
worker keeps the execution layer independently deployable while the first
architecture slice is being built.
"""

from __future__ import annotations

import asyncio
import json
import os
import socket
from datetime import datetime, timezone
from typing import Any

from config import get_settings
from redis.asyncio import Redis
from redis.exceptions import ResponseError, TimeoutError as RedisTimeoutError

settings = get_settings()
STREAM_NAME = settings.agent_task_stream
RESULT_STREAM_NAME = settings.agent_result_stream
GROUP_NAME = os.getenv("AGENT_TASK_GROUP", "agent-workers")
CONSUMER_NAME = os.getenv("AGENT_CONSUMER_NAME", socket.gethostname())
REDIS_URL = settings.redis_url


async def ensure_group(redis: Redis) -> None:
    try:
        await redis.xgroup_create(STREAM_NAME, GROUP_NAME, id="0", mkstream=True)
    except ResponseError as exc:
        if "BUSYGROUP" not in str(exc):
            raise


async def handle_task(task_id: str, payload: dict[str, Any]) -> dict[str, Any]:
    await asyncio.sleep(0.2)
    return {
        "task_id": task_id,
        "status": "success",
        "summary": "Agent worker scaffold processed the task.",
        "received": payload,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }


async def run() -> None:
    redis = Redis.from_url(REDIS_URL, decode_responses=True)
    await ensure_group(redis)
    print(
        json.dumps(
            {
                "event": "worker_started",
                "stream": STREAM_NAME,
                "group": GROUP_NAME,
                "consumer": CONSUMER_NAME,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )

    while True:
        try:
            messages = await redis.xreadgroup(
                groupname=GROUP_NAME,
                consumername=CONSUMER_NAME,
                streams={STREAM_NAME: ">"},
                count=5,
                block=5000,
            )
        except RedisTimeoutError:
            print(json.dumps({"event": "worker_idle"}, ensure_ascii=False), flush=True)
            continue

        if not messages:
            print(json.dumps({"event": "worker_idle"}, ensure_ascii=False), flush=True)
            continue

        for _, entries in messages:
            for message_id, fields in entries:
                payload = dict(fields)
                result = await handle_task(message_id, payload)
                await redis.xadd(
                    RESULT_STREAM_NAME,
                    {"result": json.dumps(result, ensure_ascii=False)},
                )
                await redis.xack(STREAM_NAME, GROUP_NAME, message_id)
                print(json.dumps({"event": "task_done", "message_id": message_id}, ensure_ascii=False), flush=True)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
