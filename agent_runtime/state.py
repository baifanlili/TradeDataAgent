from pydantic import BaseModel, Field


class AgentState(BaseModel):
    """Shared state passed across the Data Agent workflow."""

    domain: str = "b2b_trade"
    user_question: str
    dataset_id: str | None = None
    retrieved_context: list[str] = Field(default_factory=list)
    analysis_plan: dict = Field(default_factory=dict)
    tool_calls: list[dict] = Field(default_factory=list)
    analysis_result: dict = Field(default_factory=dict)
    chart_paths: list[str] = Field(default_factory=list)
    report_markdown: str | None = None
    trace_id: str | None = None
