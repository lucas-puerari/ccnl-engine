"""Direct cases for the additional-month probation exit rule."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.services import effective_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.decision.services import (
    probation_exit_decisions,
)
from italian_payroll_engine.extra_month.liquidation.services import run_settlements
from italian_payroll_engine.extra_month.probation.rules import (
    excludes_ordinary,
    probation_exit_exclusion,
)
from italian_payroll_engine.extra_month.qualification.services import (
    worker_accrual_rule,
    worker_probation_exit,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.schedule.rules import due_at_the_end
from italian_payroll_engine.extra_month.services import _standalone_accrual, run_accrual
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present

_ID = "metalmeccanico-artigianato"
_HIRE = date(2026, 3, 1)
_END = date(2026, 3, 31)
_OFFICE = WorkerCategory.IMPIEGATO
_INSIDE = EmploymentPeriod(_HIRE, _END, probation_until=_END)


@pytest.mark.parametrize(
    ("period", "excluded"),
    [
        (None, False),
        (EmploymentPeriod(_HIRE, probation_until=_END), False),
        (EmploymentPeriod(_HIRE, _END), False),
        (EmploymentPeriod(_HIRE, _END, probation_until=date(2026, 3, 30)), False),
        (
            EmploymentPeriod(
                date(2024, 11, 1),
                date(2024, 11, 18),
                probation_until=date(2024, 11, 20),
            ),
            False,
        ),
        (
            EmploymentPeriod(
                date(2024, 11, 1),
                date(2024, 11, 19),
                probation_until=date(2024, 11, 20),
            ),
            True,
        ),
        (_INSIDE, True),
    ],
)
def test_operative_clause(period: EmploymentPeriod | None, excluded: bool) -> None:
    """The signed exclusion needs an exit date and a stated, unpassed trial."""
    clause = load_ccnl(_ID).parameters.probation_exit_exclusion
    assert clause is not None
    assert probation_exit_exclusion(clause, period) is (clause if excluded else None)
    assert probation_exit_exclusion(None, period) is None


def test_scope_of_exclusion() -> None:
    """Only a covered category and contract use the exclusion."""
    ccnl = load_ccnl(_ID)
    clause = ccnl.parameters.probation_exit_exclusion
    assert clause is not None
    assert clause.covers(_OFFICE, apprentice=False)
    assert not clause.covers(_OFFICE, apprentice=True)
    assert not clause.covers(None, apprentice=False)
    assert clause.model_copy(update={"applies_to_unknown_category": True}).covers(
        None, apprentice=False
    )
    assert not clause.covers(WorkerCategory.OPERAIO, apprentice=False)
    assert clause.model_copy(update={"categories": frozenset()}).covers(
        None, apprentice=False
    )
    assert clause.model_copy(update={"applies_to_apprentices": True}).covers(
        _OFFICE, apprentice=True
    )
    assert worker_accrual_rule(ccnl, "4", _OFFICE).probation_exit == clause
    assert (
        worker_accrual_rule(ccnl, "4", _OFFICE, apprentice=True).probation_exit is None
    )
    assert worker_accrual_rule(ccnl, "4", WorkerCategory.OPERAIO).probation_exit is None


def test_only_named_installment_removed() -> None:
    """The removal of the thirteenth does not remove a fourteenth."""
    calendar = effective_calendar(load_ccnl("commercio-confcommercio"), 2026, None)
    rule = worker_accrual_rule(load_ccnl(_ID), "4", _OFFICE)
    remaining = due_at_the_end(calendar, _INSIDE, rule)
    assert [extra.kind for extra in remaining] == [ExtraMonthKind.FOURTEENTH]


def _request() -> PeriodCalculationRequest:
    """Build the office worker's final payroll input.

    Returns:
        The March regular run request.
    """
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=_END,
        ccnl_id=_ID,
        level_code="4",
        run=PayrollRun.regular(2026, 3),
        category=_OFFICE,
        employment_period=_INSIDE,
    )


def test_exclusion_decision_only_on_the_final_salary_run() -> None:
    """Only the final salary run records the sourced zero for the thirteenth."""
    ccnl = load_ccnl(_ID).model_copy(update={"ruleset": None})
    request = _request()
    (denial,) = probation_exit_decisions(request, ccnl)
    assert denial.inputs == {
        "kind": "thirteenth",
        "scope": "termination_settlement",
        "ended_on": _END.isoformat(),
    }
    assert (denial.amount, denial.status, denial.capability, denial.rule_version) == (
        Decimal(0),
        CalculationStatus.FINAL,
        "base_salary",
        "2026",
    )
    assert denial.source is not None
    opening = request.opening_state
    closed = replace(
        opening,
        accrual=replace(
            opening.accrual, competence_runs=(PayrollRun.regular(2026, 3).identifier,)
        ),
    )
    terminal = replace(
        request, run=PayrollRun(year=2026, month=3, run_kind=RunKind.TERMINATION)
    )
    assert probation_exit_decisions(terminal, ccnl) == (denial,)
    for other in (
        replace(terminal, opening_state=closed),
        replace(request, employment_period=None),
        replace(request, employment_period=EmploymentPeriod(_HIRE)),
        replace(request, employment_period=EmploymentPeriod(_HIRE, _END)),
        replace(request, category=WorkerCategory.OPERAIO),
        replace(request, run=PayrollRun.regular(2026, 2)),
        replace(request, run=PayrollRun.fourteenth(2026, 3)),
    ):
        assert probation_exit_decisions(other, ccnl) == ()


@pytest.mark.parametrize("day", [20, 30], ids=["before-payment", "after-payment"])
def test_construction_exclusion_only_changes_the_final_settlement(day: int) -> None:
    """The ordinary run is unchanged and the exit never adds a fourteenth."""
    end = date(2026, 6, day)
    request = replace(
        _request(),
        ccnl_id="edilizia-artigianato-cna",
        level_code="5",
        period_id=PeriodId(year=2026, month=6),
        run=PayrollRun.fourteenth(2026, 6),
        payment_date=date(2026, 6, 28),
        employment_period=EmploymentPeriod(date(2026, 4, 1), end, probation_until=end),
    )
    paid = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert paid.period_gross == Decimal("544.82")
    final = replace(
        request,
        run=PayrollRun.regular(2026, 6),
        payment_date=end,
        opening_state=(
            paid.closing_state if request.payment_date < end else request.opening_state
        ),
    )
    ccnl = load_ccnl(request.ccnl_id)
    assert [a.kind for a in run_settlements(final, ccnl)] == [ExtraMonthKind.THIRTEENTH]
    decisions = probation_exit_decisions(final, ccnl)
    if request.payment_date < end:
        assert decisions == ()
    else:
        (denial,) = decisions
        assert denial.inputs["kind"] == "fourteenth"
        assert denial.inputs["scope"] == "termination_settlement"
        assert denial.amount == 0
        assert denial.source is not None


def test_late_standalone_run_cannot_pay_the_excluded_installment() -> None:
    """An extra run after termination cannot bypass the signed exclusion."""
    ccnl = load_ccnl(_ID)
    request = replace(
        _request(),
        run=PayrollRun.thirteenth(2026, 12),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 24),
    )
    assert run_settlements(request, ccnl) == ()
    accrual = run_accrual(request, ccnl, date(2026, 12, 1))
    assert accrual is not None
    assert accrual.fraction == 0
    unstated = EmploymentPeriod(_HIRE, _END)
    with pytest.raises(InvalidInputError, match="liquidates"):
        run_settlements(replace(request, employment_period=unstated), ccnl)
    assert (
        run_settlements(replace(request, run=PayrollRun.fourteenth(2026, 12)), ccnl)
        == ()
    )
    assert (
        run_settlements(replace(_request(), run=PayrollRun.thirteenth(2026, 3)), ccnl)
        == ()
    )


def test_ordinary_exclusion_uses_the_workers_operative_clause() -> None:
    """Only a covered installment of a covered worker is denied."""
    ccnl = load_ccnl(_ID)
    request = _request()
    kind = ExtraMonthKind.THIRTEENTH
    clause = worker_probation_exit(request, ccnl)
    assert clause is not None
    assert (
        worker_probation_exit(replace(request, category=WorkerCategory.OPERAIO), ccnl)
        is None
    )
    assert excludes_ordinary(clause, kind)
    assert not excludes_ordinary(clause, ExtraMonthKind.FOURTEENTH)
    assert not excludes_ordinary(
        clause.model_copy(update={"settlement_only": True}), kind
    )
    assert not excludes_ordinary(None, kind)


def test_probation_exclusion_uses_level_category_but_excludes_apprentices() -> None:
    """The level establishes the office category; the apprentice is excluded."""
    ccnl = load_ccnl(_ID)
    clause = present(ccnl.parameters.probation_exit_exclusion).model_copy(
        update={
            "categories": frozenset({_OFFICE}),
            "applies_to_apprentices": False,
            "applies_to_unknown_category": False,
        }
    )
    level = ccnl.levels[0].model_copy(update={"category": _OFFICE})
    ccnl = ccnl.model_copy(
        update={
            "levels": (level, *ccnl.levels[1:]),
            "parameters": ccnl.parameters.model_copy(
                update={"probation_exit_exclusion": clause}
            ),
        }
    )
    request = replace(_request(), level_code=level.code, category=None)
    assert worker_probation_exit(request, ccnl) == clause
    assert (
        worker_probation_exit(replace(request, contract_type=Apprentice(12)), ccnl)
        is None
    )


def test_ordinary_exit_zeroes_standalone_and_planned_accrual() -> None:
    """Three twelfths become zero with a known exit, regardless of payment day."""
    end = date(2026, 12, 31)
    first = end.replace(day=1)
    run = PayrollRun.thirteenth(2026, 12)
    ccnl = load_ccnl(_ID)
    request = replace(
        _request(),
        run=run,
        period_id=PeriodId(2026, 12),
        payment_date=end.replace(day=24),
        employment_period=EmploymentPeriod(date(2026, 10, 1), end, probation_until=end),
    )
    counted = _standalone_accrual(request, ccnl, first, ExtraMonthKind.THIRTEENTH, run)
    assert counted.fraction == Decimal("0.25")
    standalone = run_accrual(request, ccnl, first)
    estimated = replace(
        counted, day_units=Decimal("0.25"), partial_months=1, undetermined=True
    )
    planned = run_accrual(replace(request, extra_month_accrual=estimated), ccnl, first)
    assert standalone is not None
    assert standalone == planned
    assert (standalone.fraction, standalone.day_units, standalone.partial_months) == (
        Decimal(0),
        Decimal(0),
        0,
    )
    assert standalone.undetermined is False
    assert probation_exit_decisions(request, ccnl)[0].inputs["scope"] == "ordinary_run"
