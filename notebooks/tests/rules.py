import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_IMPORT_ROOTS = {"marimo", "altair", "polars", "numpy", "scipy", "sympy", "learn", "open_textbook"}
WRITE_NAMES = ("write_", "sink_", "savefig", "to_csv", "to_json")
MAX_FUNCTION_LINES = 20


def notebooks() -> list[Path]:
    return sorted(path for folder in ("methods", "suspension") for path in (ROOT / folder).glob("[ms][0-9][0-9]_*.py"))


def notebook_id(path: Path) -> str:
    return path.name[:3]


def _is_cell(node: ast.FunctionDef) -> bool:
    for decorator in node.decorator_list:
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        if isinstance(target, ast.Attribute) and target.attr == "cell":
            return True
    return False


def _dotted(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_dotted(node.value)}.{node.attr}"
    return ""


def _import_violation(module: str) -> list[str]:
    root = module.split(".")[0]
    if root in ALLOWED_IMPORT_ROOTS or root in sys.stdlib_module_names:
        return []
    return [f"unlisted import {module}"]


def _discarded_outputs(cell: ast.FunctionDef) -> list[str]:
    """marimo shows only a cell's last expression; an earlier bare mo.*/learn.* call is lost."""
    body = [stmt for stmt in cell.body if not isinstance(stmt, ast.Return)]
    found = []
    for stmt in body[:-1]:
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            name = _dotted(stmt.value.func)
            if name.split(".")[0] in ("mo", "learn") and name != "mo.stop":
                found.append(f"discarded output {name}() at line {stmt.lineno}")
    return found


def _call_violations(node: ast.Call) -> list[str]:
    name = _dotted(node.func)
    if name == "open":
        modes = [a.value for a in node.args[1:2] if isinstance(a, ast.Constant)]
        modes += [k.value.value for k in node.keywords if k.arg == "mode" and isinstance(k.value, ast.Constant)]
        if any(flag in str(m) for m in modes for flag in "wax+"):
            return ["open() for writing"]
    if name.rsplit(".", 1)[-1].startswith(WRITE_NAMES) or name.endswith(("write_text", "write_bytes")):
        return [f"write call {name}"]
    return []


def _latex_labels(node: ast.Call) -> list[str]:
    """Radio labels do not render LaTeX, so a Question's option keys must be plain text."""
    if not _dotted(node.func).endswith("Question"):
        return []
    options = [k.value for k in node.keywords if k.arg == "options" and isinstance(k.value, ast.Dict)]
    keys = [key.value for d in options for key in d.keys if isinstance(key, ast.Constant)]
    return [f"LaTeX in option label {key!r}" for key in keys if "$" in str(key) or "\\" in str(key)]


def violations(source: str) -> list[str]:
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found += _import_violation(alias.name)
        elif isinstance(node, ast.ImportFrom):
            found += _import_violation(node.module or "")
        elif isinstance(node, ast.ClassDef):
            found.append(f"class {node.name}")
        elif isinstance(node, ast.FunctionDef) and _is_cell(node):
            found += _discarded_outputs(node)
        elif isinstance(node, ast.FunctionDef):
            length = (node.end_lineno or node.lineno) - node.lineno + 1
            if length > MAX_FUNCTION_LINES:
                found.append(f"function {node.name} has {length} lines")
        elif isinstance(node, ast.Call):
            found += _call_violations(node) + _latex_labels(node)
    return found
