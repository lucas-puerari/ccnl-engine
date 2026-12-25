"""Whether a scenario of the census expects the run to stop.

A test that passes with ``pytest.raises(<error>, match=<words>)`` around the run has
seen the run stop with those words.  The module reads the source of the test; it
imports nothing of the engine.
"""

from __future__ import annotations

import ast
from typing import TYPE_CHECKING

from scripts.completeness.scenarios import REFERENCE_CASE, ROOT

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ["expects_refusal"]


def _function(tree: ast.Module, names: list[str]) -> ast.FunctionDef | None:
    """Return the test function the node id names.

    Returns:
        The function, in its class when it has one; ``None`` when not found.
    """
    body: list[ast.stmt] = tree.body
    for name in names:
        for statement in body:
            if isinstance(statement, ast.ClassDef) and statement.name == name:
                body = statement.body
                break
            if isinstance(statement, ast.FunctionDef) and statement.name == name:
                return statement
    return None


def _raises(node: ast.AST) -> bool:
    """Return whether *node* is a ``with pytest.raises(..., match=...)``.

    Returns:
        ``False`` for a call without ``match``: any error would pass.
    """
    if not isinstance(node, ast.With):
        return False
    calls = [i.context_expr for i in node.items if isinstance(i.context_expr, ast.Call)]
    return any(
        isinstance(call.func, ast.Attribute)
        and call.func.attr == "raises"
        and any(keyword.arg == "match" for keyword in call.keywords)
        for call in calls
    )


def expects_refusal(scenario: str, root: Path = ROOT) -> bool:
    """Return whether the test of *scenario* passes only when the run stops.

    Returns:
        ``False`` for a reference case, a test that is not there and one with
        no expected error or with one whose words it does not check.
    """
    file, _, rest = scenario.partition("::")
    path = root / file
    if scenario.startswith(REFERENCE_CASE) or not path.is_file():
        return False
    names = [part.partition("[")[0] for part in rest.split("::")]
    found = _function(ast.parse(path.read_text(encoding="utf-8")), names)
    return found is not None and any(map(_raises, ast.walk(found)))
