"""DuckDB query tool placeholder."""

from tools.schemas import DuckDBQueryArgs, ToolResult


def query_duckdb(args: DuckDBQueryArgs) -> ToolResult:
    return ToolResult(ok=False, summary="DuckDB query tool is not implemented yet.", data={"sql": args.sql})

