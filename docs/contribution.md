# 贡献指南

## 开发环境

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## 适合贡献的方向

- 新增指标口径。
- 新增示例 SQL。
- 新增合成数据规则。
- 新增 Eval case。
- 新增图表类型。
- 完善 DuckDB / pandas 工具。
- 改进报告模板。

## 约定

- 关键工具输入输出使用 Pydantic Schema。
- 报告结论必须来自工具结果。
- 新增分析能力时补充至少一个 Eval case。
- 中文文档统一使用 UTF-8。

