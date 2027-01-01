"""What the engine facade hands to the catalog and to the tax year."""

from __future__ import annotations

from decimal import getcontext, localcontext
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import PayrollEngine, api
from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import TaxYearResult
    from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan

_ENGINE = PayrollEngine.bundled()


def test_the_contracts_of_a_family_are_listed_alone() -> None:
    """Sport has one contract in the bundle."""
    contracts = _ENGINE.list_contracts("sport")

    assert [c.ccnl_id for c in contracts] == ["impianti-sportivi-sport"]


def test_the_levels_are_those_of_the_subsector_asked_for() -> None:
    """Lubrificanti classifies its workers from F to Q1."""
    levels = _ENGINE.list_levels(
        "chimica-farmaceutica-federchimica", subsector="lubrificanti"
    )

    assert [lv.code for lv in levels] == [
        *("F", "I", "H", "G", "E", "D", "C", "B", "A", "Q2", "Q1")
    ]


def test_a_level_ceased_before_the_period_is_left_out() -> None:
    """Pelletteria industria has no level 1 left in March 2026."""
    ccnl = "pelli-cuoio-industria-assopellettieri"

    every = _ENGINE.list_levels(ccnl)
    march = _ENGINE.list_levels(ccnl, period=PeriodId(2026, 3))

    assert [lv.code for lv in march] == [lv.code for lv in every if lv.code != "1"]
    assert len(march) == len(every) - 1


def test_the_ruleset_of_the_contract_asked_for_is_inspected() -> None:
    """A CNEL code names the ruleset of its contract."""
    assurance = _ENGINE.inspect_ruleset("H077")

    assert assurance == _ENGINE.inspect_ruleset("impianti-sportivi-sport")
    assert assurance != _ENGINE.inspect_ruleset("acconciatura-estetica-confartigianato")


def test_what_is_no_tax_year_plan_is_refused() -> None:
    """The facade checks the plan before it computes any run."""
    with pytest.raises(InvalidInputError, match="TaxYearPlan"):
        _ENGINE.calculate_tax_year(cast("TaxYearPlan", object()))


def test_a_state_of_no_tax_year_does_not_close() -> None:
    """The facade applies the year-end rule to the state it is given."""
    with pytest.raises(InvalidInputError, match="bound to no tax year"):
        _ENGINE.close_tax_year(PeriodState.zero())
    with pytest.raises(InvalidInputError, match="closing_state"):
        _ENGINE.close_tax_year(cast("PeriodState", object()))


def test_a_tax_year_runs_on_the_data_and_the_mode_of_the_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Patched: a computed year would need payslips."""
    seen: dict[str, object] = {}

    computed = cast("TaxYearResult", object())

    def record(plan: object, **given: object) -> TaxYearResult:
        seen.update(given, plan=plan, precision=getcontext().prec)
        return computed

    monkeypatch.setattr(api, "_calculate_tax_year", record)
    monkeypatch.setattr(api, "tax_year_plan", lambda plan: plan)
    engine = PayrollEngine.bundled(mode=EngineMode.OPERATIONAL)
    plan = cast("TaxYearPlan", "the plan")

    with localcontext() as outer:
        outer.prec = 5
        assert engine.calculate_tax_year(plan) is computed
    assert seen == {
        "plan": "the plan",
        "repo": engine._repo,
        "resolver": engine._resolver,
        "bundle_version": engine._repo.bundle_version,
        "mode": EngineMode.OPERATIONAL,
        "precision": ENGINE_CONTEXT.prec,
    }
