"""Which run posts the monthly pay of a month, on stub requests."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.proration.policies import (
    partial_span,
    unposted,
)
from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_MARCH = PayrollRun.regular(2026, 3).identifier
_FEBRUARY = PayrollRun.regular(2026, 2).identifier


def _request(
    *,
    closed: tuple[object, ...] = (),
    worked: tuple[int, ...] | None = None,
    period: EmploymentPeriod | None = None,
) -> PeriodCalculationRequest:
    pattern = (
        None if worked is None else SimpleNamespace(works_in=lambda m: m in worked)
    )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2026, month=3),
            opening_state=SimpleNamespace(
                accrual=SimpleNamespace(competence_runs=closed)
            ),
            work_pattern=pattern,
            employment_period=period,
        ),
    )


@pytest.mark.parametrize(
    ("kind", "closed", "posted_by"),
    [
        (RunKind.ADJUSTMENT, (), "corrected_run"),
        (RunKind.TERMINATION, (_MARCH,), str(_MARCH)),
        (RunKind.TERMINATION, (_FEBRUARY,), None),
        (RunKind.REGULAR, (_MARCH,), None),
        (RunKind.THIRTEENTH, (_MARCH,), None),
    ],
)
def test_another_run_posts_the_pay(
    kind: RunKind, closed: tuple[object, ...], posted_by: str | None
) -> None:
    """An adjustment never posts it, a termination not after the regular run."""
    expected = None if posted_by is None else RunProration(None, posted_by=posted_by)

    assert unposted(_request(closed=closed), kind) == expected


@pytest.mark.parametrize(
    ("kind", "worked", "idle"),
    [
        (RunKind.REGULAR, (1, 2), True),
        (RunKind.TERMINATION, (1, 2), True),
        (RunKind.REGULAR, (3,), False),
        (RunKind.REGULAR, None, False),
        (RunKind.FOURTEENTH, (1, 2), False),
    ],
)
def test_a_month_the_pattern_does_not_work_is_idle(
    kind: RunKind, worked: tuple[int, ...] | None, *, idle: bool
) -> None:
    """Only the runs that pay the month: an extra month is no monthly pay."""
    expected = RunProration(None, idle=True) if idle else None

    assert unposted(_request(worked=worked), kind) == expected


@pytest.mark.parametrize(
    ("kind", "period", "span"),
    [
        (RunKind.REGULAR, None, None),
        (RunKind.REGULAR, EmploymentPeriod(date(2026, 1, 1)), None),
        (
            RunKind.REGULAR,
            EmploymentPeriod(date(2026, 3, 9)),
            (date(2026, 3, 9), date(2026, 3, 31)),
        ),
        (
            RunKind.TERMINATION,
            EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 20)),
            (date(2026, 3, 1), date(2026, 3, 20)),
        ),
        (RunKind.THIRTEENTH, EmploymentPeriod(date(2026, 3, 9)), None),
    ],
    ids=["no-period", "whole", "hired", "ended", "thirteenth"],
)
def test_the_days_employed_of_a_partial_month(
    kind: RunKind, period: EmploymentPeriod | None, span: tuple[date, date] | None
) -> None:
    """The span of the month for the runs that pay it."""
    assert partial_span(_request(period=period), kind) == span
