"""The Python snippet of the demo reproduces the scenario it shows."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    import types

_APP_PY = Path(__file__).resolve().parents[4] / "demo" / "app.py"
_SCENARIOS = [
    {
        "ccnl": "metalmeccanico-federmeccanica",
        "level": "C1",
        "contract": "permanent",
        "headcount": 200,
        "seniority_months": 0,
        "regione": "IT-25",
        "comune": "F205",
    },
    {
        "ccnl": "commercio-confcommercio",
        "level": "4",
        "contract": "fixed_term",
        "headcount": 50,
        "part_time_pct": 60,
        "seniority_months": 72,
        "first_enrolled_after_1995": True,
    },
    {
        "ccnl": "metalmeccanico-federmeccanica",
        "level": "C1",
        "contract": "apprentice",
        "apprentice_months": 18,
        "track": "professionalizzante_36",
        "headcount": 200,
    },
    {
        "ccnl": "alimentari-pmi-unionalimentari",
        "level": "P6",
        "contract": "permanent",
        "headcount": 50,
        "subsector": "panificazione_industriale",
    },
    {
        "ccnl": "metalmeccanico-federmeccanica",
        "level": "C3",
        "contract": "permanent",
        "category": "impiegato",
        "headcount": 50,
        "regione": "IT-88",
        "comune": "A192",
    },
    {
        "ccnl": "lavanderie-industriali-assosistema",
        "level": "B1",
        "contract": "permanent",
        "category": "impiegato",
        "headcount": 50,
    },
    {
        "ccnl": "lavoro-domestico-non-convivente",
        "level": "B",
        "contract": "permanent",
        "headcount": 1,
        "part_time_pct": 63,
    },
]


@pytest.fixture(scope="module")
def demo_app() -> types.ModuleType:
    """Load demo/app.py without adding demo/ to sys.path permanently.

    Returns:
        The loaded demo app module.
    """
    spec = importlib.util.spec_from_file_location("_test_demo_app_snippet", _APP_PY)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["_test_demo_app_snippet"] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "params", _SCENARIOS, ids=lambda p: f"{p['ccnl']}-{p['level']}-{p['contract']}"
)
def test_snippet_prints_the_figures_of_the_demo(
    demo_app: types.ModuleType, params: dict[str, object]
) -> None:
    """Run as a script, the snippet prints the gross, net and cost shown."""
    encoded = json.dumps(params)
    code = json.loads(demo_app.scenario_snippet(encoded))["code"]
    shown = json.loads(demo_app.compute_salary(encoded))
    printed = io.StringIO()

    with contextlib.redirect_stdout(printed):
        exec(compile(code, "<snippet>", "exec"), {})

    lines = dict(line.split(": ") for line in printed.getvalue().splitlines())
    assert float(lines["Lordo"]) == pytest.approx(shown["annual_gross"])
    assert float(lines["Netto"]) == pytest.approx(shown["annual_net"])
    assert float(lines["Costo datore"]) == pytest.approx(shown["annual_employer_cost"])
    assert lines["Pagabile"] == str(shown["payability"] == "payable")


@pytest.mark.parametrize("params", _SCENARIOS[3:5])
def test_shared_plan_reproduces_three_totals(
    demo_app: types.ModuleType, params: dict[str, object]
) -> None:
    """The two CCNL-specific inputs survive the shared plan and snippet."""
    encoded = json.dumps(params)
    code = json.loads(demo_app.scenario_snippet(encoded))["code"]
    result = json.loads(demo_app.compute_salary(encoded))
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        exec(compile(code, "<snippet>", "exec"), {})
    totals = dict(line.split(": ") for line in output.getvalue().splitlines())
    assert float(totals["Lordo"]) == pytest.approx(result["annual_gross"])
    assert float(totals["Netto"]) == pytest.approx(result["annual_net"])
    assert float(totals["Costo datore"]) == pytest.approx(
        result["annual_employer_cost"]
    )
    if params.get("subsector"):
        assert 'subsector="panificazione_industriale"' in code
    else:
        assert "WorkerCategory.IMPIEGATO" in code
        assert 'regione="IT-88"' in code
        assert 'comune_belfiore="A192"' in code


def test_snippet_imports_the_public_api_only(demo_app: types.ModuleType) -> None:
    """The snippet is code a caller copies: no internal module."""
    code = json.loads(demo_app.scenario_snippet(json.dumps(_SCENARIOS[-1])))["code"]
    modules = {
        line.split()[1]
        for line in code.splitlines()
        if line.startswith("from italian_payroll_engine")
    }

    assert modules == {"italian_payroll_engine", "italian_payroll_engine.inputs"}


def test_a_level_reserved_to_a_subsector_names_it(demo_app: types.ModuleType) -> None:
    """Alimentari PMI P6 exists in industrial bakery only: the form asks for it."""
    levels = {
        lv["code"]: lv["subsectors"]
        for lv in json.loads(
            demo_app.load_ccnl_levels("alimentari-pmi-unionalimentari")
        )
    }
    params = {
        "ccnl": "alimentari-pmi-unionalimentari",
        "level": "P6",
        "contract": "permanent",
        "headcount": 50,
    }

    assert levels["P6"] == ["panificazione_industriale"]
    assert "error" in json.loads(demo_app.compute_salary(json.dumps(params)))
    assert "error" not in json.loads(
        demo_app.compute_salary(
            json.dumps({**params, "subsector": "panificazione_industriale"})
        )
    )
