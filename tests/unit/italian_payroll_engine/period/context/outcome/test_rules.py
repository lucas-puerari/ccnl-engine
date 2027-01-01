"""Calendar coverage of the leaves that suspend Fondo Est."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    SicknessEpisode,
    WorkEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.context.outcome.rules import (
    _leave_days,
    in_unpaid_leave,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.term.rules import DailyQuota, SicknessTerms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_FEBRUARY = (date(2026, 2, 1), date(2026, 2, 28))
_FIRST = date(2026, 2, 2)
_SECOND = date(2026, 2, 3)
_FOURTH = date(2026, 2, 5)
_FIFTH = date(2026, 2, 6)


@pytest.mark.parametrize(
    ("no_pay_due", "reason", "expected"),
    [
        pytest.param(True, "family_leave", {_FIRST, _SECOND}, id="unpaid-leave"),
        pytest.param(True, DISCIPLINARY_SUSPENSION, set(), id="discipline"),
        pytest.param(False, "strike", set(), id="strike"),
        pytest.param(None, None, set(), id="pay-unspecified"),
    ],
)
def test_only_confirmed_unpaid_absences_other_than_misconduct_hold_days(
    no_pay_due: bool | None, reason: str | None, expected: set[date]
) -> None:
    """The kind of leave matters; no pay alone does not make a suspension leave."""
    event = AbsenceEvent(
        _FIRST, Decimal(16), end_date=_SECOND, no_pay_due=no_pay_due, reason=reason
    )

    assert _leave_days(event, _FEBRUARY, SicknessTerms()) == expected


def _short_comporto_terms(span: tuple[date, date]) -> SicknessTerms:
    """Build terms for a short sickness protection period.

    Returns:
        Pay terms with a three-day comporto.
    """
    return SicknessTerms(
        employed=span,
        rules=SickPayRules(
            InpsSickPayRates(
                carenza_days=3,
                bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
                annual_max_days=180,
                coverage=(SickPayCoverage(covered=False, source="synthetic test"),),
            ),
            inps_cover=False,
            ccnl=SicknessRules(
                max_duration_days=3,
                carenza_integration_rate=Decimal(1),
                full_pay_integration_rate=Decimal(1),
            ),
        ),
        quota=DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        chain=MonthlyPayChain(base=Decimal(2600), seniority=Decimal(0), allowances=()),
    )


@pytest.mark.parametrize(
    ("span", "rule_applies", "expected"),
    [
        pytest.param((_FOURTH, _FIFTH), True, {_FOURTH, _FIFTH}, id="past-limit"),
        pytest.param((_FIRST, _FIFTH), True, set(), id="includes-protected-days"),
        pytest.param((_FOURTH, _FIFTH), False, set(), id="no-sickness-rule"),
    ],
)
def test_sickness_holds_days_only_if_its_entire_span_is_past_the_comporto(
    span: tuple[date, date], *, rule_applies: bool, expected: set[date]
) -> None:
    """With a three-day comporto, only days 4 and 5 are past the limit."""
    episode = SicknessEpisode("episode", _FIRST, _FIFTH)
    terms = (
        _short_comporto_terms(span) if rule_applies else SicknessTerms(employed=span)
    )

    assert _leave_days(episode, span, terms) == expected


def _context(run: PayrollRun, *events: WorkEvent) -> RunContext:
    """Build the contract and pay terms without calculating a payslip.

    Returns:
        The Commercio run context with the given events.
    """
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=run.year, month=run.month),
        run=run,
        payment_date=date(run.year, run.month, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(20)),
        category=WorkerCategory.IMPIEGATO,
        events=events,
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _parental(first: date) -> ParentalLeaveEvent:
    """Build a parental leave event starting on the stated day.

    Returns:
        Leave through the end of February, with no prior leave taken.
    """
    return ParentalLeaveEvent(
        first,
        _FEBRUARY[1],
        child_born_on=date(2020, 1, 1),
        taken=ParentalLeaveTaken(0, 0, 0),
    )


@pytest.mark.parametrize(
    ("event", "without_pay", "expected"),
    [
        pytest.param(_parental(_FEBRUARY[0]), False, True, id="all-calendar-days"),
        pytest.param(_parental(_SECOND), False, False, id="one-working-day-uncovered"),
        pytest.param(
            AbsenceEvent(
                _FIRST,
                Decimal(192),
                end_date=_FEBRUARY[1],
                no_pay_due=True,
                working_days=24,
            ),
            True,
            True,
            id="only-initial-sunday-uncovered",
        ),
        pytest.param(
            AbsenceEvent(
                _FEBRUARY[0],
                Decimal(192),
                end_date=_FEBRUARY[1],
                no_pay_due=True,
                working_days=24,
                reason=DISCIPLINARY_SUSPENSION,
            ),
            True,
            False,
            id="unpaid-but-not-leave",
        ),
    ],
)
def test_month_requires_leave_coverage_on_the_days_that_matter(
    event: WorkEvent, *, without_pay: bool, expected: bool
) -> None:
    """A gap on Sunday 1 February is allowed when the month has no pay."""
    ctx = _context(PayrollRun.regular(2026, 2), event)

    assert in_unpaid_leave(ctx, without_pay=without_pay) is expected


def test_extra_month_run_is_not_in_unpaid_leave() -> None:
    """A thirteenth-month run posts no employed days to classify as leave."""
    ctx = _context(PayrollRun.thirteenth(2026, 12))

    assert in_unpaid_leave(ctx, without_pay=False) is False
