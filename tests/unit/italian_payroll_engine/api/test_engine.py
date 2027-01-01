"""What the engine facade hands to the catalog and to the tax year."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, Inexact, getcontext, localcontext
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine import PayrollEngine, api
from italian_payroll_engine.amount.policies import ENGINE_CONTEXT
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.opening.provider.services import OpeningBalances
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.inputs import ImportedRatei
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.pay_item.policies import PolicyResolver
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.year.competence import services as competence
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
    from italian_payroll_engine.year.results import CompetenceYearResult, TaxYearResult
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


@pytest.mark.parametrize(
    "policies", [None, PolicyResolver([])], ids=["default", "injected"]
)
def test_constructor_selects_policies_in_simulation_by_default(
    policies: PolicyResolver | None,
) -> None:
    """Use bundled policies only when the caller provides no resolver."""
    expected = bundled_policies() if policies is None else policies

    engine = PayrollEngine(policies=policies)

    assert engine.mode is EngineMode.SIMULATION
    assert engine._resolver is expected


class _VersionedRepository(BundledKnowledgeRepository):
    """Use the bundled rules with a distinct version stamp."""

    @property
    def bundle_version(self) -> str:
        """Version the facade must propagate to its results."""
        return "unit-bundle-1"


class _BeforePayslipError(Exception):
    """Stop at the period calculation boundary without computing a payslip."""


def test_a_period_uses_the_request_and_configuration_of_the_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Check the facade's handoff where the next step would compute a payslip."""
    repo = _VersionedRepository()
    policies = PolicyResolver([])
    engine = PayrollEngine(repository=repo, policies=policies, mode="operational")
    request = period(commercio_l4(), 1)
    expected = request.calculation_request()
    precision: list[int] = []

    def stop(*_args: object, **_kwargs: object) -> None:
        precision.append(getcontext().prec)
        raise _BeforePayslipError

    calculate = Mock(side_effect=stop)
    monkeypatch.setattr(api, "_calculate_period", calculate)

    with localcontext() as caller:
        caller.prec = 5
        with pytest.raises(_BeforePayslipError):
            engine.calculate_period(request)
        assert caller.prec == 5

    calculate.assert_called_once_with(
        expected,
        repo=repo,
        resolver=policies,
        bundle_version="unit-bundle-1",
        mode=EngineMode.OPERATIONAL,
    )
    assert precision == [ENGINE_CONTEXT.prec]


def test_a_competence_year_reports_the_version_and_mode_of_the_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Read the real year result after planning but before computing any runs."""
    repo = _VersionedRepository()
    policies = PolicyResolver([])
    engine = PayrollEngine(repository=repo, policies=policies, mode="operational")
    calculate = competence.calculate_competence_year

    def plan_only(
        plan: CompetenceYearPlan,
        *,
        repo: KnowledgeRepository,
        resolver: PolicyResolver,
        bundle_version: str | None = None,
        mode: EngineMode = EngineMode.SIMULATION,
    ) -> CompetenceYearResult:
        """Check run settings unobservable without computing a payment.

        Returns:
            The year result with no computed payments.
        """
        assert resolver is policies
        assert getcontext().prec == ENGINE_CONTEXT.prec
        return calculate(
            plan,
            repo=repo,
            resolver=resolver,
            bundle_version=bundle_version,
            mode=mode,
            limit=0,
        )

    monkeypatch.setattr(competence, "calculate_competence_year", plan_only)
    plan = year(commercio_l4())

    with localcontext() as caller:
        caller.prec = 5
        result = engine.calculate_competence_year(plan)
        assert caller.prec == 5

    assert result.period_results == ()
    assert result.bundle_version == "unit-bundle-1"
    assert result.mode is EngineMode.OPERATIONAL


def test_opening_balance_import_keeps_the_weight_of_liquidated_ratei() -> None:
    """A low-precision caller cannot round the weight carried from imported ratei."""
    balances = OpeningBalances(
        tax_year=2026,
        inps_bases=(),
        recoveries=(),
        surtax_obligations=(),
        extra_month_windows=(
            ImportedRatei(
                ExtraMonthKind.THIRTEENTH,
                2026,
                date(2026, 4, 30),
                matured=Decimal(4),
                liquidated=Decimal(1),
                weighted=Decimal("2.5"),
            ),
        ),
    )
    expected = Decimal("0.625")  # One of four twelfths with a combined weight of 2.5.

    with localcontext() as caller:
        caller.prec = 2
        caller.traps[Inexact] = True
        state = PayrollEngine.import_opening_balances(balances)

    (window,) = state.accrual.extra_month_windows
    assert window.liquidated_weighted == expected
