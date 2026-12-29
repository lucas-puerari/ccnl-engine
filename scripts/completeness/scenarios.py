"""Check the scenarios a census row names against what verifies it for real.

A scenario is one of two kinds:

- a pytest node id (``tests/...py::test_name``, with its class and its
  parameter id when it has them).  It exists only when pytest collects that
  exact node: a class, a parameter id or a function pytest does not collect
  is no scenario.  :func:`collect` runs ``pytest --collect-only`` once, over
  the files the census names, and :func:`node_errors` compares strings.  A
  collected node verifies the row only when it runs the CCNL of the census:
  its parameter id names the CCNL, or the test, its class or its module
  declares it with the marker ``census("<ccnl_id>")`` (``"*"`` for a test
  across every CCNL), read from the source by :func:`declared_ccnls`.
- a reference case link, ``reference_case:<name>#<output>``.  It names a
  case of :data:`scripts.provenance.reference_case.check.CASES_DIR` and the
  output of the case that verifies the row.  :func:`case_errors` requires
  that the case is valid (:func:`verification_errors`), that it runs the
  CCNL of the census (``inputs.ccnl_id``), that the output is an axis or an
  element the case declares, and that the case runs the variant of the
  row.  A variant other than ``all`` is the name of an input of the case
  joined to its value, in lower snake case: ``level_code_b1`` for a case
  with ``"level_code": "B1"``.

The module reads files and runs pytest; it imports nothing of the engine.
"""

from __future__ import annotations

import ast
import re
import subprocess  # noqa: S404 - runs pytest of this repository only
import sys
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Final

from scripts.provenance.reference_case.check import (
    CASES_DIR,
    load_case,
    verification_errors,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

__all__ = [
    "ALL",
    "REFERENCE_CASE",
    "ROOT",
    "case_errors",
    "case_variants",
    "collect",
    "declared_ccnls",
    "node_errors",
    "scenario_files",
]

ROOT: Final = Path(__file__).resolve().parents[2]
REFERENCE_CASE: Final = "reference_case:"
#: The variant of a row whose institute does not vary.
ALL: Final = "all"
#: pytest exit status when it collects nothing.
_NO_TESTS: Final = 5
_NOT_SNAKE: Final = re.compile(r"[^a-z0-9]+")
#: The CCNL files of the bundle, whose names are the CCNL ids.
_AGREEMENTS: Final = "src/italian_payroll_engine/knowledge/agreement"


def scenario_files(scenarios: Iterable[str], root: Path = ROOT) -> tuple[str, ...]:
    """Return the test files the node ids of *scenarios* name.

    Only Python files inside *root* that exist are kept: a node id of
    another file names nothing pytest can collect, so it stays an error.

    Returns:
        The relative paths, sorted and unique.
    """
    found: set[str] = set()
    for scenario in scenarios:
        if scenario.startswith(REFERENCE_CASE):
            continue
        file = scenario.partition("::")[0]
        path = (root / file).resolve()
        if file.endswith(".py") and path.is_relative_to(root) and path.is_file():
            found.add(file)
    return tuple(sorted(found))


def collect(files: Iterable[str], root: Path = ROOT) -> frozenset[str]:
    """Return the node ids pytest collects from *files*.

    pytest runs once, without the coverage options of the project
    (``-o addopts=``), with the import mode of the project.

    Returns:
        The exact node ids; empty when *files* is empty.

    Raises:
        RuntimeError: When the collection fails (an import or a syntax
            error), so a broken file never reads as a missing scenario.
    """
    paths = sorted(set(files))
    if not paths:
        return frozenset()
    command = [
        sys.executable,
        "-m",
        "pytest",
        "--collect-only",
        "-q",
        "-o",
        "addopts=",
        "--import-mode=importlib",
        "-p",
        "no:cacheprovider",
        *paths,
    ]
    done = subprocess.run(  # noqa: S603 - fixed argv, paths checked by scenario_files
        command, cwd=root, capture_output=True, text=True, check=False
    )
    if done.returncode not in {0, _NO_TESTS}:
        output = f"{done.stdout}{done.stderr}"
        msg = f"pytest collection failed ({done.returncode}):\n{output}"
        raise RuntimeError(msg)
    return frozenset(line.strip() for line in done.stdout.splitlines() if "::" in line)


def node_errors(
    scenario: str, collected: frozenset[str], ccnl_id: str, root: Path = ROOT
) -> tuple[str, ...]:
    """Return why the pytest node id *scenario* verifies nothing for *ccnl_id*.

    Returns:
        One message when pytest does not collect that exact node, or when
        the node does not run *ccnl_id*: neither its parameter id names it
        nor the test declares it (:func:`declared_ccnls`); empty otherwise.
    """
    if scenario not in collected:
        return (f"no collected test {scenario}",)
    params = scenario.rpartition("[")[2] if scenario.endswith("]") else ""
    if params and ccnl_id in _named_ccnls(params, root):
        return ()
    declared = declared_ccnls(scenario, root)
    if ccnl_id in declared or "*" in declared:
        return ()
    message = (
        f"{scenario} does not run {ccnl_id}: its parameters do not name it and "
        f'it declares no census("{ccnl_id}")'
    )
    return (message,)


def _named_ccnls(params: str, root: Path) -> frozenset[str]:
    """Return the CCNLs of the bundle a parameter id names.

    A CCNL is named when its id stands between hyphens or the ends of the id;
    one inside a longer id it names (``turismo-federalberghi`` in
    ``turismo-federalberghi-alberghi-minori``) is not.

    Returns:
        The ids named.
    """
    return _named(params, _bundled(root))


@cache
def _bundled(root: Path) -> frozenset[str]:
    return frozenset(p.stem for p in (root / _AGREEMENTS).glob("*.json"))


@cache
def _named(params: str, known: frozenset[str]) -> frozenset[str]:
    found = {
        c
        for c in known
        if re.search(rf"(^|-){re.escape(c)}(-|\]$)", params) is not None
    }
    return frozenset(c for c in found if not any(c != o and c in o for o in found))


def _census_marks(node: ast.expr) -> set[str]:
    """Return the CCNL ids of the ``pytest.mark.census`` calls in *node*.

    Returns:
        The string arguments of each call, for a decorator, a list of marks
        or a single mark; empty for anything else.
    """
    found: set[str] = set()
    for item in ast.walk(node):
        if (
            isinstance(item, ast.Call)
            and isinstance(item.func, ast.Attribute)
            and item.func.attr == "census"
        ):
            found.update(
                a.value
                for a in item.args
                if isinstance(a, ast.Constant) and isinstance(a.value, str)
            )
    return found


@cache
def _statements(source: str) -> list[ast.stmt]:
    return ast.parse(source).body


def declared_ccnls(scenario: str, root: Path = ROOT) -> frozenset[str]:
    """Return the CCNLs the test of *scenario* declares with ``census``.

    The marks of the module (``pytestmark``), of the class and of the
    function named by the node id all count.

    Returns:
        The declared CCNL ids, ``*`` among them for a cross-CCNL test.
    """
    file, _, rest = scenario.partition("::")
    names = [part.partition("[")[0] for part in rest.split("::")]
    found: set[str] = set()
    body = _statements((root / file).read_text(encoding="utf-8"))
    for statement in body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "pytestmark" for t in statement.targets
        ):
            found |= _census_marks(statement.value)
    for name in names:
        match = next(
            (
                s
                for s in body
                if isinstance(s, ast.ClassDef | ast.FunctionDef) and s.name == name
            ),
            None,
        )
        if match is None:
            break
        for decorator in match.decorator_list:
            found |= _census_marks(decorator)
        body = list(match.body) if isinstance(match, ast.ClassDef) else []
    return frozenset(found)


def _snake(value: object) -> str:
    return _NOT_SNAKE.sub("_", str(value).lower()).strip("_")


def case_variants(case: Mapping[str, object]) -> frozenset[str]:
    """Return the variants a reference case runs.

    Returns:
        ``all`` and ``<input>_<value>`` in lower snake case for each scalar
        input of the case but the CCNL id.
    """
    inputs = case.get("inputs")
    if not isinstance(inputs, dict):
        return frozenset({ALL})
    return frozenset({ALL}) | {
        f"{key}_{_snake(value)}"
        for key, value in inputs.items()
        if key != "ccnl_id" and isinstance(value, str | int | float)
    }


def _labels(case: Mapping[str, object]) -> frozenset[str]:
    labels: set[str] = set()
    for key in ("axes", "elements"):
        value = case.get(key)
        if isinstance(value, list):
            labels.update(str(item) for item in value)
    return frozenset(labels)


def case_errors(
    scenario: str, ccnl_id: str, variant: str, cases_dir: Path = CASES_DIR
) -> tuple[str, ...]:
    """Return why the reference case link *scenario* verifies nothing.

    Args:
        scenario: ``reference_case:<name>#<output>``.
        ccnl_id: The CCNL of the census.
        variant: The variant of the row.
        cases_dir: Where the reference cases are.

    Returns:
        One message per broken link: no such case, an invalid case, a case
        of another CCNL, an output the case does not verify, a variant it
        does not run.
    """
    name, _, output = scenario.removeprefix(REFERENCE_CASE).partition("#")
    path = cases_dir / f"{name}.json"
    if not name or "/" in name or not path.is_file():
        return (f"no reference case {scenario}",)
    if not output:
        return (f"reference case {scenario} names no output (#<output>)",)
    case = load_case(path)
    if verification_errors(case):
        return (f"reference case {scenario} is not valid",)
    errors: list[str] = []
    inputs = case.get("inputs")
    owner = inputs.get("ccnl_id") if isinstance(inputs, dict) else None
    if owner != ccnl_id:
        errors.append(f"reference case {scenario} runs {owner}, not {ccnl_id}")
    if output not in _labels(case):
        errors.append(f"reference case {scenario} does not verify {output}")
    if variant not in case_variants(case):
        errors.append(f"reference case {scenario} does not run variant {variant}")
    return tuple(errors)
