from pydantic import BaseModel, Field


class TraceStep(BaseModel):
    task_id: str
    step_id: str
    node_name: str
    tool_name: str | None = None
    tool_args: dict = Field(default_factory=dict)
    tool_result: dict = Field(default_factory=dict)
    latency_ms: int | None = None
    error_message: str | None = None

