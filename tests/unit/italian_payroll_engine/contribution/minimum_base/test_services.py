"""Minimum INPS base of a run by qualifica, through the period calculation.

INPS circ. 6/2026 allegato 1, Tabella A: the daily minimum of a qualifica
other than the 58.13 of D.L. 463/1983 art. 7 c. 1 (Agricoltura: impiegato
67.84, dirigente 128.65, operaio 51.70, kept by art. 7 c. 5 from the
adjustment to 58.13).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.minimum_base.services import (
    _position,
    _scheduled_days,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import (
    WorkPattern,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
)
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("pattern", "expected"),
    [
        (None, None),
        (WorkPattern(months=frozenset({3})), None),
        (WorkPattern(weekday_hours=tuple(map(Decimal, (0, 0, 0, 0, 1, 8, 0)))), 2),
    ],
)
def test_scheduled_days(pattern: WorkPattern | None, expected: int | None) -> None:
    """An explicit calendar can include Saturdays but exclude Sundays."""
    request = SimpleNamespace(work_pattern=pattern)
    ctx = cast("RunContext", SimpleNamespace(request=request))
    assert _scheduled_days(ctx, (date(2026, 3, 27), date(2026, 3, 29))) == expected


@pytest.mark.parametrize(
    ("partial", "use_schedule", "scheduled", "absent"),
    [(True, True, 20, 5), (True, False, None, 6), (False, True, None, 6)],
)
def test_only_partial_months_using_the_pattern_count_exact_absences(
    *, partial: bool, use_schedule: bool, scheduled: int | None, absent: int
) -> None:
    """From March 4 there are 20 weekdays; one unpaid week is 5, not 6."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="commercio-confcommercio",
            level_code="4",
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2026, 3, 4)) if partial else None,
            work_pattern=WorkPattern(
                weekday_hours=tuple(map(Decimal, (8, 8, 8, 8, 8, 0, 0)))
            ),
            events=(
                AbsenceEvent(
                    date(2026, 3, 9),
                    Decimal(40),
                    end_date=date(2026, 3, 13),
                    working_days=5,
                ),
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    position = _position(ctx, run_events(ctx).totals, use_schedule=use_schedule)
    assert (position.scheduled_days, position.absent.days) == (scheduled, absent)
