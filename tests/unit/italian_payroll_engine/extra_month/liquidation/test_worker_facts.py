"""The facts of the worker a stand-alone final payslip counts the ratei with."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.extra_month.liquidation.services import (
    run_settlements,
    settlement_issues,
)
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.run.models import PayrollRun
from tests.unit.italian_payroll_engine.extra_month.liquidation.test_services import (
    _request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_DOMESTIC = "lavoro-domestico-convivente"
_COMMERCIO = "commercio-confcommercio"


def _domestic(seniority: SeniorityFact | None) -> PeriodCalculationRequest:
    injury = WorkInjuryEvent(date(2026, 1, 1), date(2026, 6, 30))
    return replace(
        _request(),
        ccnl_id=_DOMESTIC,
        level_code="BS",
        seniority=seniority,
        events=(injury,),
    )


def _thirteenth(
    request: PeriodCalculationRequest, ccnl_id: str = _COMMERCIO
) -> ExtraMonthAccrual:
    (found,) = (
        a
        for a in run_settlements(request, load_ccnl(ccnl_id))
        if a.kind.value == "thirteenth"
    )
    return found


@pytest.mark.parametrize(("months", "ratei"), [(0, 0), (6, 1), (24, 6), (None, 6)])
def test_an_injury_stops_the_ratei_by_the_seniority(
    months: int | None, ratei: int
) -> None:
    """Lavoro domestico art. 39 c. 3: hurt on 1 January, ended on 30 June.

    A new hire keeps the post 10 days: January has 10 of them, under the 15
    of a rateo.  From six months it is 45 days, to 14 February: January
    alone.  Over two years it is 180, to 29 June: the six months.
    """
    fact = (
        None
        if months is None
        else SeniorityFact(months, date(2026, 1, 1), SenioritySource.PAYSLIP)
    )

    assert _thirteenth(_domestic(fact), _DOMESTIC).accrued == Decimal(ratei)


def test_the_clause_of_the_ccnl_counts_the_months() -> None:
    """The accrual names the rule of the CCNL, not the default of the engine."""
    assert _thirteenth(_request()).rule.rule == (
        f"ccnl/{_COMMERCIO}:parameters.accrual_rule"
    )


def test_an_absence_of_unknown_effect_leaves_the_ratei_undetermined() -> None:
    """All March, whether it suspends the accrual not stated: six ratei or five."""
    absence = AbsenceEvent(
        date(2026, 3, 1), Decimal(22), end_date=date(2026, 3, 31), suspends_accrual=None
    )
    found = _thirteenth(replace(_request(), events=(absence,)))

    assert (found.accrued, found.undetermined) == (Decimal(6), True)
    assert _thirteenth(_request()).undetermined is False


def test_a_paid_window_and_unknown_absences_are_two_issues() -> None:
    """A thirteenth closed in March and a January closed before the run."""
    request = _request()
    closed = (
        PayrollRun.regular(2026, 1).identifier,
        PayrollRun.thirteenth(2026, 3).identifier,
    )
    state = PeriodState(accrual=EmploymentAccrualState(competence_runs=closed))
    issues = settlement_issues(
        replace(request, opening_state=state),
        load_ccnl(_COMMERCIO),
        run_settlements(request, load_ccnl(_COMMERCIO)),
    )

    assert [issue.code for issue in issues] == [
        "extra_month_paid_before_termination",
        "termination_window_absences_unknown",
    ]
    assert [(issue.capability, issue.status, issue.blocks) for issue in issues] == [
        ("base_salary", CalculationStatus.INCOMPLETE, True),
        ("base_salary", CalculationStatus.PROVISIONAL, True),
    ]


def test_two_extra_months_paid_early_are_named_in_a_fixed_order() -> None:
    """Both closed in March: the kinds are no strings, and sort by their name."""
    request = _request()
    closed = (
        PayrollRun.thirteenth(2026, 3).identifier,
        PayrollRun.fourteenth(2026, 3).identifier,
    )
    state = PeriodState(accrual=EmploymentAccrualState(competence_runs=closed))
    issues = settlement_issues(
        replace(request, opening_state=state), load_ccnl(_COMMERCIO), ()
    )
    early = [i for i in issues if i.code == "extra_month_paid_before_termination"]

    assert [issue.message.split()[1] for issue in early] == ["fourteenth", "thirteenth"]


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_the_category_picks_the_clause(category: WorkerCategory) -> None:
    """A clause by category (Lavanderie industriali arts. 111 and 120)."""
    ccnl = load_ccnl(_COMMERCIO)
    clause = ccnl.parameters.accrual_rule
    params = ccnl.parameters.model_copy(
        update={"accrual_rule_by_category": {WorkerCategory.OPERAIO: clause}}
    )
    ccnl = ccnl.model_copy(update={"parameters": params})
    found = run_settlements(replace(_request(), category=category), ccnl)

    named = {"accrual_rule_by_category[operaio]" in a.rule.rule for a in found}
    assert named == {category is WorkerCategory.OPERAIO}
