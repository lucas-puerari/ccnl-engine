"""Servizi ambientali art. 5 c. 11: half or whole month, the 50.00 by the days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.compensation.proration.rules import MonthProration
from italian_payroll_engine.compensation.proration.services import run_proration
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_CCNL = load_ccnl("igiene-ambientale-utilitalia")
_EDR, _FIFTY = (
    next(a for a in _CCNL.level_by_code("C1").fixed_allowances if a.code == code)
    for code in ("EDR", "INDEMN_INT")
)
_CHAIN = MonthlyPayChain(
    Decimal(2600), Decimal(260), ((_EDR, Decimal(26)), (_FIFTY, Decimal(52)))
)


def _run(ended: date, until: date | None = date(2026, 8, 1)) -> RunProration:
    """Prorate the month of a dismissal.

    Returns:
        The proration of the run.
    """
    facts: dict[str, object] = {
        "employment_period": EmploymentPeriod(
            started_on=date(2026, ended.month - 1, 1),
            ended_on=ended,
            ended_by=TerminationCause.DISMISSAL,
            probation_until=until,
        ),
        "period_id": SimpleNamespace(year=2026, month=ended.month),
        "opening_state": SimpleNamespace(accrual=SimpleNamespace(competence_runs=())),
        "weekly_rest_day": Weekday.SUNDAY,
        "roles": frozenset(),
        "level_code": "C1",
        "employer": EmployerProfile(headcount=Headcount(50)),
    }
    facts |= dict.fromkeys((
        "work_pattern",
        "contract_type",
        "full_time_week_days",
        "rota",
        "weekly_hours",
        "full_time_weekly_hours",
        "paid_holiday_days",
        "service_percentage_pay",
        "home_work",
    ))
    facts |= {"individual_elements": (), "events": (), "higher_duties": ()}
    request = cast("PeriodCalculationRequest", SimpleNamespace(**facts))
    return run_proration(request, _CCNL, RunKind.REGULAR, None)


def _euro(*amounts: int) -> tuple[Decimal, ...]:
    return tuple(map(Decimal, amounts))


def _amounts(run: RunProration) -> tuple[Decimal, ...]:
    """Return the paid items.

    Returns:
        The base, the seniority, the EDR and the 50.00.
    """
    paid = run.apply(_CHAIN)
    return paid.base, paid.seniority, *(amount for _, amount in paid.allowances)


@pytest.mark.parametrize(
    ("ended", "amounts"),
    [
        (date(2026, 6, 10), (1300, 130, 13, 18)),
        (date(2026, 6, 15), (1300, 130, 13, 26)),
        (date(2026, 6, 16), (2600, 260, 26, 28)),
        (date(2026, 2, 10), (1300, 130, 13, 16)),
        (date(2026, 2, 16), (2600, 260, 26, 26)),
    ],
    ids=["the_10th", "the_15th", "the_16th", "february", "february_end"],
)
def test_half_or_whole(ended: date, amounts: tuple[int, ...]) -> None:
    """By 26, June 1 to 10, 15 and 16 have 9, 13 and 14 days; February 8 and 13.

    To the 15th February has 12 days and whole 24: the shares are of the month.
    """
    run = _run(ended)
    assert _amounts(run) == _euro(*amounts)
    assert run.notice is None
    assert run.employed is not None
    assert run.employed.last == ended
    assert run.employed_codes == ("INDEMN_INT",)


def test_past_the_probation_the_days() -> None:
    """Nine days of 26, and no allowance apart."""
    run = _run(date(2026, 6, 10), until=date(2026, 6, 9))
    assert _amounts(run) == _euro(900, 90, 9, 18)
    assert (run.employed, run.employed_codes) == (None, ())


def test_a_probation_not_stated() -> None:
    """The days are paid with a notice, not on the 15th with its 13 days."""
    run = _run(date(2026, 6, 10), until=None)
    assert _amounts(run) == _euro(900, 90, 9, 18)
    assert run.notice is not None
    assert run.notice.fact == "probation_until"
    assert _run(date(2026, 6, 15), until=None).notice is None


def test_the_half_of_a_month_of_fewer_days() -> None:
    """By 26, 1 to 14 February has 12 days: the clause would pay 13."""
    span = date(2026, 2, 1), date(2026, 2, 14)
    counted = MonthProration.of(DailyDivisorMethod.BY_26, span)
    assert counted is not None
    run = RunProration(
        span,
        counted.paying(Decimal("0.5")),
        employed=counted,
        employed_codes=("INDEMN_INT",),
    )
    assert _amounts(run) == _euro(1300, 130, 13, 24)


def test_days_worth_the_whole_month_pay_it() -> None:
    """A span with every day of the month: the allowance is whole."""
    span = date(2026, 6, 1), date(2026, 6, 30)
    counted = MonthProration.of(DailyDivisorMethod.BY_26, span)
    assert counted is not None
    run = RunProration(span, counted, employed=counted, employed_codes=("INDEMN_INT",))
    assert _amounts(run) == _euro(2600, 260, 26, 52)
