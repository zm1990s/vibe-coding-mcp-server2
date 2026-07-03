"""语法自检：ast.parse 遍历 src/scm_mcp_server/ 下全部 .py 文件。

任一文件存在语法错误则 pytest.fail，全部通过才算 PASS。
"""
import ast
import pathlib
import pytest

SRC_ROOT = pathlib.Path(__file__).parent.parent / "src" / "scm_mcp_server"


def _collect_py_files():
    return sorted(SRC_ROOT.rglob("*.py"))


@pytest.mark.parametrize("py_file", _collect_py_files(), ids=lambda f: str(f.relative_to(SRC_ROOT)))
def test_syntax(py_file: pathlib.Path):
    source = py_file.read_text(encoding="utf-8")
    try:
        ast.parse(source, filename=str(py_file))
    except SyntaxError as exc:
        pytest.fail(f"SyntaxError in {py_file.relative_to(SRC_ROOT)}: {exc}")
