"""Termination ratei on a stand-alone final payslip."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.services import effective_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import MonthlyRateiEvent
from italian_payroll_engine.extra_month.balance.rules import with_weighted_balance
from italian_payroll_engine.extra_month.liquidation import services
from italian_payroll_engine.extra_month.liquidation.services import (
    run_settlements,
    settlement_issues,
)
from italian_payroll_engine.extra_month.qualification.services import (
    run_non_accruing_days,
    termination_settlements,
    unknown_accrual_days,
    worker_accrual_rule,
)
from italian_payroll_engine.extra_month.reduced_pay.rules import with_reduced_pay
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

_CCNL = load_ccnl("commercio-confcommercio")


def _request() -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=6),
        payment_date=date(2026, 6, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        run=PayrollRun.regular(2026, 6),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 30)),
    )


def test_june_final_payslip_counts_only_worked_months_of_both_ratei() -> None:
    """Jan + June work: 2/12 thirteenth and 2/12 July-payable fourteenth.

    At June 30 the July 1 payment is after termination, so both accrued
    extra months settle on June's regular run, not a July extra run.
    """
    request = replace(_request(), work_pattern=WorkPattern(months=frozenset({1, 6})))
    accrued = run_settlements(request, _CCNL)
    assert {a.kind.value: a.accrued * a.scale for a in accrued} == {
        "thirteenth": Decimal(2),
        "fourteenth": Decimal(2),
    }


@pytest.mark.parametrize("explicit_run", [True, False], ids=["regular", "bare"])
def test_only_an_earlier_regular_run_of_this_year_marks_absences_unknown(
    explicit_run: bool,
) -> None:
    """Closing January leaves five earlier months unknown; a 2025 run does not."""
    request = _request()
    if not explicit_run:
        request = replace(request, run=None)
    settlements = run_settlements(request, _CCNL)
    january = PayrollRun.regular(2026, 1).identifier
    old = PayrollRun.regular(2025, 1).identifier
    for closed, expected in (
        ((), ()),
        ((old,), ()),
        ((january,), ("termination_window_absences_unknown",)),
    ):
        state = PeriodState(accrual=EmploymentAccrualState(competence_runs=closed))
        issues = settlement_issues(
            replace(request, opening_state=state), _CCNL, settlements
        )
        assert tuple(issue.code for issue in issues) == expected


def test_a_regular_run_before_termination_pays_only_its_own_ratei_by_consent() -> None:
    """May pays one twelfth of each extra month, not the full six-month window."""
    request = replace(
        _request(),
        period_id=PeriodId(year=2026, month=5),
        payment_date=date(2026, 5, 28),
        run=PayrollRun.regular(2026, 5),
        events=(MonthlyRateiEvent(date(2026, 5, 15)),),
    )

    accruals = run_settlements(request, _CCNL)

    assert {a.kind.value: a.accrued * a.scale for a in accruals} == {
        "thirteenth": Decimal(1),
        "fourteenth": Decimal(1),
    }


def test_termination_run_does_not_liquidate_again_after_regular_run_closes() -> None:
    """A closed June regular run owns the settlement and its early-payment issue."""
    closed = (
        PayrollRun.thirteenth(2026, 3).identifier,
        PayrollRun.regular(2026, 6).identifier,
    )
    request = replace(
        _request(),
        run=PayrollRun(run_kind=RunKind.TERMINATION, month=6, year=2026),
        opening_state=PeriodState(
            accrual=EmploymentAccrualState(competence_runs=closed)
        ),
    )

    assert run_settlements(request, _CCNL) == ()
    assert settlement_issues(request, _CCNL, ()) == ()


@pytest.mark.parametrize(
    ("run", "field", "feature", "message"),
    [
        pytest.param(
            PayrollRun.thirteenth(2026, 12),
            "PayrollRun.run_kind",
            "payroll_run",
            "liquidates",
            id="thirteenth-in-termination-month",
        ),
    ],
)
def test_rejects_an_extra_run_for_ratei_liquidated_at_termination(
    run: PayrollRun, field: str, feature: str, message: str
) -> None:
    """Commercio pays the thirteenth on 24 December, after the 20 December exit."""
    request = replace(
        _request(),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 24),
        run=run,
        employment_period=EmploymentPeriod(date(2026, 12, 1), date(2026, 12, 20)),
    )

    with pytest.raises(InvalidInputError, match=message) as exc:
        run_settlements(request, _CCNL)

    assert (exc.value.field, exc.value.feature) == (field, feature)


def test_termination_repricing_keeps_only_the_thirteenth_reduction(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Six June ratei less a previously lost half gives 5.5 vs. six."""
    reduced = load_ccnl("istruzione-ricerca-aran").parameters.thirteenth_reduced_pay
    assert reduced is not None
    ccnl = _CCNL.model_copy(
        update={
            "parameters": _CCNL.parameters.model_copy(
                update={"thirteenth_reduced_pay": reduced}
            )
        }
    )
    request = replace(
        _request(),
        contract_type=Apprentice(12),
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        thirteenth_reduced_ratei=Decimal("0.5"),
    )
    rule = Mock(wraps=worker_accrual_rule)
    balance = Mock(wraps=with_weighted_balance)
    unknown = Mock(wraps=unknown_accrual_days)
    reduced_pay = Mock(wraps=with_reduced_pay)
    kind_day = date(2026, 3, 10)
    monkeypatch.setattr(services, "worker_accrual_rule", rule)
    monkeypatch.setattr(services, "with_weighted_balance", balance)
    monkeypatch.setattr(services, "unknown_accrual_days", unknown)
    monkeypatch.setattr(services, "with_reduced_pay", reduced_pay)
    monkeypatch.setattr(
        services,
        "with_recorded",
        lambda *_: {ExtraMonthKind.THIRTEENTH: frozenset({kind_day})},
    )

    accruals = run_settlements(request, ccnl)

    assert {a.kind.value: a.accrued * a.scale for a in accruals} == {
        "thirteenth": Decimal("5.5"),
        "fourteenth": Decimal(6),
    }
    rule.assert_called_once_with(ccnl, "4", WorkerCategory.IMPIEGATO, apprentice=True)
    unknown.assert_called_once_with(request.events, ccnl, request)
    assert reduced_pay.call_count == 1
    assert reduced_pay.call_args.args[2:] == (frozenset({kind_day}), Decimal("0.5"))
    assert balance.call_count == 2
    for called in balance.call_args_list:
        assert called.args[1:] == ((), request.opening_state, Decimal("0.5"))


def test_issue_reconstruction_uses_the_same_calendar_and_worker_facts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only January and June are worked by the apprentice in this window."""
    pattern = WorkPattern(months=frozenset({1, 6}))
    request = replace(
        _request(),
        work_pattern=pattern,
        contract_type=Apprentice(12),
        category=WorkerCategory.IMPIEGATO,
    )
    accruals = run_settlements(request, _CCNL)
    calendar = Mock(wraps=effective_calendar)
    rule = Mock(wraps=worker_accrual_rule)
    settle = Mock(wraps=termination_settlements)
    non_accruing = Mock(wraps=run_non_accruing_days)
    monkeypatch.setattr(services, "effective_calendar", calendar)
    monkeypatch.setattr(services, "worker_accrual_rule", rule)
    monkeypatch.setattr(services, "termination_settlements", settle)
    monkeypatch.setattr(services, "run_non_accruing_days", non_accruing)

    assert settlement_issues(request, _CCNL, accruals) == ()
    calendar.assert_called_once_with(_CCNL, 2026, None, request.employment_period)
    rule.assert_called_once_with(_CCNL, "4", WorkerCategory.IMPIEGATO, apprentice=True)
    non_accruing.assert_called_once_with(request, _CCNL)
    assert settle.call_args.kwargs["pattern"] == pattern
    assert settle.call_args.args[3] == accruals[0].rule
