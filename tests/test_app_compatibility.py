"""Regression checks for the Streamlit UI source."""

import ast
from pathlib import Path


def test_app_source_compiles() -> None:
    source = Path("app.py").read_text(encoding="utf-8")
    compile(source, "app.py", "exec")


def test_bar_charts_do_not_use_unsupported_axis_keywords() -> None:
    """Streamlit 1.41.1 st.bar_chart does not accept y_min/y_max kwargs."""
    tree = ast.parse(Path("app.py").read_text(encoding="utf-8"))
    chart_calls = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if (
            isinstance(func, ast.Attribute)
            and func.attr == "bar_chart"
            and isinstance(func.value, ast.Name)
            and func.value.id == "st"
        ):
            chart_calls.append(node)
    assert chart_calls, "Expected at least one Streamlit bar_chart call"
    unsupported = {"y_min", "y_max"}
    for call in chart_calls:
        assert not (unsupported & {kw.arg for kw in call.keywords}), (
            "Remove y_min/y_max from st.bar_chart; use supported chart options."
        )
