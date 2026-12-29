"""The notice on a day of absence of a part-timer who states no pattern."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.part_time.rules import absence_notices
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.inputs import WorkPattern
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 4, 8)
_OF_MONTH = CalculationIssue(
    code="of_the_month",
    message="a notice of the month",
    status=CalculationStatus.PROVISIONAL,
    cause=IssueCause.CONDITION,
    blocks=False,
)


def _terms(
    ccnl_id: str = "commercio-confcommercio",
    *,
    part_time: bool = True,
    deduction: MonthDeduction | None = None,
) -> HourlyTerms:
    return HourlyTerms(
        ccnl=load_ccnl(ccnl_id), part_time=part_time, deduction=deduction
    )


def _settled(
    *, whole: bool = False, notice: CalculationIssue | None = None
) -> MonthDeduction:
    return MonthDeduction(Decimal(10), whole, Decimal(20), 1, notice=notice)


def _event(days: int | None = 2) -> AbsenceEvent:
    return AbsenceEvent(_DAY, Decimal(8), end_date=date(2026, 4, 9), working_days=days)


def test_a_day_without_a_pattern_has_the_notice() -> None:
    """The pay is computed, provisional, and the notice names the pattern."""
    (notice,) = absence_notices(_event(), _terms())

    assert notice == CalculationIssue(
        code="part_time_day_taken_as_horizontal",
        message=(
            "the absence from 2026-04-08 deducts 2 daily quotas of the pay at the "
            "hours of the worker, as for a horizontal part time on the days of the "
            "full-time week, and no work pattern is stated: a day of a vertical or "
            "mixed part time is worth more; state the hours of each weekday in "
            "Employment.work_pattern (WorkPattern.weekday_hours), and for such a "
            "part time the rate in AbsenceEvent.hourly_rate"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="work_pattern",
        capability="absence",
        blocks=False,
    )


@pytest.mark.parametrize(
    ("event", "terms"),
    [
        (_event(), _terms(part_time=False)),
        (_event(None), _terms()),
        (_event(), _terms("aziende-termali-federterme")),
        (_event(), _terms("metalmeccanico-federmeccanica")),
        (_event(), _terms(deduction=_settled(whole=True))),
        (_event(), replace(_terms(), pattern=WorkPattern(months=frozenset({4})))),
    ],
    ids=["full time", "hours", "by the hour", "not verified", "whole month", "pattern"],
)
def test_no_notice_where_no_daily_quota_is_taken(
    event: AbsenceEvent, terms: HourlyTerms
) -> None:
    """Nothing depends on the days the part-timer works."""
    assert absence_notices(event, terms) == ()


def test_the_notice_of_the_month_comes_first() -> None:
    """Both for a part-timer, that of the month alone at full time."""
    settled = _settled(notice=_OF_MONTH)
    codes = [i.code for i in absence_notices(_event(), _terms(deduction=settled))]

    assert codes == ["of_the_month", "part_time_day_taken_as_horizontal"]
    full = _terms(part_time=False, deduction=settled)
    assert absence_notices(_event(), full) == (_OF_MONTH,)
    without = _terms(deduction=_settled())
    assert len(absence_notices(_event(), without)) == 1
