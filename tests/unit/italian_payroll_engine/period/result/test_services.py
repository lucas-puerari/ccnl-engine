"""Local chaining and benefit reporting rules of a period result."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import FringeEvent, WelfareEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    WeeklyHours,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.result.services import _benefits, _chainable
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunEvents
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext


def _context(
    month: int,
    *,
    start_month: int,
    domestic: bool = False,
    region: str | None = None,
    municipality: str | None = None,
    events: tuple[WorkEvent, ...] = (),
) -> RunContext:
    return build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, month),
            payment_date=date(2026, month, 27),
            run=PayrollRun(
                RunKind.TERMINATION if month == 12 else RunKind.REGULAR, month, 2026
            ),
            ccnl_id="lavoro-domestico-convivente"
            if domestic
            else "commercio-confcommercio",
            level_code="A" if domestic else "4",
            employer=EmployerProfile(headcount=Headcount(1 if domestic else 20)),
            employment_period=EmploymentPeriod(
                date(2026, start_month, 1),
                date(2026, month, 27) if month == 12 else None,
            ),
            weekly_hours=WeeklyHours(Decimal(40)) if domestic else None,
            contributable_hours=ContributableHours(Decimal(100)) if domestic else None,
            opening_state=PeriodState.zero(),
            regione=region,
            comune_belfiore=municipality,
            events=events,
        ),
        bundled_repository(),
        bundled_policies(),
    )


@pytest.mark.parametrize(
    ("month", "start_month", "domestic", "region", "municipality", "chainable"),
    [
        (1, 1, False, None, None, True),
        (2, 1, False, "IT-45", "F257", False),
        (12, 12, False, None, "F257", False),
        (12, 12, False, "IT-45", None, False),
        (12, 12, False, "IT-45", "F257", True),
        (12, 12, True, None, None, True),
    ],
)
def test_only_complete_history_can_open_the_next_run(
    month: int,
    start_month: int,
    *,
    domestic: bool,
    region: str | None,
    municipality: str | None,
    chainable: bool,
) -> None:
    """Both residences are needed to chain an agent's conguaglio, not a regular run."""
    ctx = _context(
        month,
        start_month=start_month,
        domestic=domestic,
        region=region,
        municipality=municipality,
    )
    assert _chainable(ctx) is chainable


def test_benefits_value_is_not_their_taxable_base() -> None:
    """EUR 1,100 taxable fringe plus EUR 70 exempt welfare are both non-cash cost."""
    ctx = _context(
        1,
        start_month=1,
        events=(
            FringeEvent(date(2026, 1, 12), Decimal(1100)),
            WelfareEvent(date(2026, 1, 13), Decimal(70)),
        ),
    )
    events = RunEvents(*variable_events(ctx))
    benefits = _benefits(events, events.entries)
    # Art. 51 c. 3 TUIR and L. 207/2024: exceeding the EUR 1,000 threshold
    # makes the entire fringe taxable, not just the excess. Welfare stays out.
    assert benefits.value == benefits.employer_cost == 1170
    assert benefits.cash == 0
    assert benefits.inps_base == benefits.irpef_base == 1100
