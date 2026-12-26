"""The payslip part of the demo page: elements, strings and requests.

``demo/payslip.js`` reads elements by id and strings by key: these
checks pin that the page holds what it reads, that every label is translated
and that no request carries anything out of the page.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    import types

_DEMO = Path(__file__).resolve().parents[4] / "demo"
_HTML = (_DEMO / "payslip.html").read_text(encoding="utf-8")
_JS = (_DEMO / "payslip.js").read_text(encoding="utf-8")
_LANGS = {
    path.stem: json.loads(path.read_text(encoding="utf-8"))
    for path in sorted((_DEMO / "localization").glob("*.json"))
}


@pytest.fixture(scope="module")
def payslip() -> types.ModuleType:
    """Load demo/payslip.py outside sys.path.

    Returns:
        The module.
    """
    spec = importlib.util.spec_from_file_location(
        "_test_demo_payslip_page", _DEMO / "payslip.py"
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("lang", sorted(_LANGS))
def test_every_label_is_translated(lang: str, payslip: types.ModuleType) -> None:
    """Static keys, and the keys built from the codes of payslip.py."""
    keys = set(re.findall(r'\b(?:t|setStatus)\("([\w.]+)"', _JS))
    keys |= set(re.findall(r'data-i18n="(payslip\.[\w.]+)"', _HTML))
    keys |= {f"payslip.element.{code}" for code in (*payslip.ELEMENT_CODES, "other")}
    keys |= {
        f"payslip.discarded.{kind}"
        for kind in (*payslip._PERSONAL, "hire_date", "sensitive_element")
    }
    assert keys - set(_LANGS[lang]) == set()


def test_the_page_loads_the_script_after_the_engine() -> None:
    """payslip.js uses t() of page.js and py() of engine.js, which wires it."""
    order = [_HTML.index(f'src="{name}.js?') for name in ("page", "engine", "payslip")]
    assert order == sorted(order)
    assert "ready: wirePayslip" in _HTML


def test_nothing_leaves_the_page() -> None:
    """The script fetches two files of the demo and sends nothing."""
    assert re.findall(r"fetch\(([^,)]+)", _JS) == [
        '"./payslip.py?build=WHEEL_BUILD"',
        "SAMPLE",
    ]
    assert 'const SAMPLE = "./sample-payslip.pdf?' in _JS
    for name in ("http", "POST", "sendBeacon", "XMLHttpRequest", "WebSocket", "<form"):
        assert name not in _JS
    assert "<form" not in _HTML
    assert "docs.google.com" not in _HTML


def test_pdfjs_is_served_by_the_demo() -> None:
    """No third-party request while a payslip is open: pdf.js is local."""
    assert re.search(r'const PDFJS = "\./vendor/pdfjs/', _JS)
    assert re.search(r'const PDFJS_WORKER = "\./vendor/pdfjs/', _JS)
    assert "isEvalSupported: false" in _JS


def test_nothing_is_stored_in_the_browser() -> None:
    """No storage, no URL carries the reading."""
    for name in ("localStorage", "sessionStorage", "indexedDB", "history.", "location"):
        assert name not in _JS


def test_payslip_py_does_not_replace_the_simulator(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Load app.py and then payslip.py as the page does.

    The simulator still computes, and the reader answers through its module.
    """
    monkeypatch.chdir(tmp_path)
    scope: dict[str, object] = {"__name__": "__main__"}
    exec((_DEMO / "app.py").read_text(encoding="utf-8"), scope)
    params = json.dumps({
        "ccnl": "commercio-confcommercio",
        "level": "4",
        "contract": "permanent",
        "headcount": 20,
    })
    compute = scope["compute_salary"]
    assert callable(compute)
    before = json.loads(compute(params))
    loader = re.search(r"const LOAD_PAYSLIP = \[(.*?)\]\.join", _JS, re.DOTALL)
    assert loader is not None
    lines = re.findall(r'"((?:[^"\\]|\\.)*)"', loader.group(1))
    scope["_payslip_source"] = (_DEMO / "payslip.py").read_text(encoding="utf-8")
    try:
        exec("\n".join(lines), scope)
    finally:
        sys.modules.pop("payslip", None)
    after = json.loads(compute(params))
    assert "error" not in after
    assert after["annual_net"] == before["annual_net"]
    module = scope["_payslip"]
    assert json.loads(module.compare_payslip(json.dumps({"ccnl": "other"}))) == {  # type: ignore[attr-defined]
        "error": "missing_facts"
    }


def _defined(script: str) -> set[str]:
    """Return the names a demo script defines at its top level.

    Returns:
        Functions, classes and assigned names.
    """
    names: set[str] = set()
    for node in ast.parse((_DEMO / script).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.FunctionDef | ast.ClassDef):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def test_the_reader_and_the_simulator_define_no_name_twice() -> None:
    """Even loaded in one namespace, neither replaces a name of the other."""
    assert _defined("app.py") & _defined("payslip.py") <= {"__all__"}
