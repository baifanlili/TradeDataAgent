from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    ok: bool
    summary: str
    data: dict = Field(default_factory=dict)


class DuckDBQueryArgs(BaseModel):
    sql: str
    dataset_id: str | None = None

