"""Properties of the extra months across paths and of the events of a run.

Review M19 asks property tests for the findings M01-M14:

- equivalence: the quattordicesima of a plan is the same on the competence
  year, the tax year, the next period and the single period, whatever the
  hours change to, the month an absence suspends accrual in and its length;
- conservation: a takeover with ratei already paid pays the ratei left at
  no more weight than they matured;
- uniqueness and validity in time: a second TFR settlement, a day of work
  outside the employment and a paternity day in two events are refused
  before any item.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    OvertimeEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
)
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from tests.integration.italian_payroll_engine.extra_month.test_takeover_paths import (
    _opening,
    paths,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
    year,
)

_SETTINGS = settings(max_examples=10, deadline=None)
_CCNLS = st.sampled_from([
    "commercio-confcommercio",
    "pubblici-esercizi-fipe-angem",
    "turismo-federalberghi",
])


@cache
def _whole_fourteenth() -> Decimal:
    return paths(year(commercio_l4()))[0].period_gross


@_SETTINGS
@given(
    ccnl_id=_CCNLS,
    change_month=st.one_of(st.none(), st.integers(2, 12)),
    hours=st.sampled_from([Decimal(20), Decimal(30)]),
    absence_month=st.one_of(st.none(), st.integers(1, 6)),
    worked=st.integers(5, 25),
)
def test_the_fourteenth_is_the_same_on_every_path(
    ccnl_id: str,
    change_month: int | None,
    hours: Decimal,
    absence_month: int | None,
    worked: int,
) -> None:
    """Hours changed in any month, an absence suspending accrual in any month."""
    changes = (
        ()
        if change_month is None
        else (
            EmploymentChange(
                date(2026, change_month, 1), weekly_hours=WeeklyHours(hours)
            ),
        )
    )
    periods = {}
    if absence_month is not None:
        last = monthrange(2026, absence_month)[1]
        periods[absence_month] = replace(
            RESIDENT_ALGHERO,
            events=(
                AbsenceEvent(
                    date(2026, absence_month, min(worked, last - 1) + 1),
                    Decimal(8),
                    hourly_rate=Decimal(10),
                    end_date=date(2026, absence_month, last),
                    suspends_accrual=True,
                ),
            ),
        )
    plan = year(
        replace(commercio_l4(), ccnl_id=ccnl_id), periods=periods, changes=changes
    )

    found = paths(plan)
    assert len({r.period_gross for r in found}) == 1
    assert len({r.period_net for r in found}) == 1


@_SETTINGS
@given(
    paid=st.integers(0, 3),
    weight=st.sampled_from([None, 3]),
    change_month=st.integers(4, 6),
)
def test_a_takeover_pays_no_more_than_it_matured(
    paid: int, weight: int | None, change_month: int
) -> None:
    """Three ratei imported, some paid: every path agrees, never above six less paid.

    The ratei left never pay more than six full ratei less those paid.
    """
    changes = (
        EmploymentChange(
            date(2026, change_month, 1), weekly_hours=WeeklyHours(Decimal(20))
        ),
    )
    opening = _opening(
        3, paid, None if weight is None else int(weight) if weight == 3 else None
    )
    plan = year(commercio_l4(), opening_state=opening, changes=changes)

    found = paths(plan)
    gross = {r.period_gross for r in found}
    assert len(gross) == 1
    assert gross.pop() <= _whole_fourteenth() * (6 - paid) / 6 + Decimal("0.01")


@_SETTINGS
@given(day=st.integers(1, 31), copies=st.integers(2, 3))
def test_a_settlement_is_stated_once_and_on_the_end(day: int, copies: int) -> None:
    """Two or more TFR settlements, or one dated off the end, are refused."""
    ended = date(2026, 1, 31)
    employment = commercio_l4(
        EmploymentPeriod(
            date(2026, 1, 1),
            ended,
            ended_by=TerminationCause.RESIGNATION,
            just_cause=False,
            naspi_case=NaspiCase.ORDINARY,
        )
    )
    for events in (
        (TerminationTFREvent(ended),) * copies,
        (TerminationTFREvent(date(2026, 1, day)),) if day != 31 else (),
    ):
        if not events:
            continue
        with pytest.raises(InvalidInputError):
            period(employment, 1, facts=replace(RESIDENT_ALGHERO, events=events))


@_SETTINGS
@given(day=st.integers(1, 15))
def test_no_work_outside_the_employment(day: int) -> None:
    """Overtime before the hire on 16 January is refused."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 16)))
    event = OvertimeEvent(
        date(2026, 1, day), Decimal(2), weekly_hours_before=Decimal(40)
    )
    with pytest.raises(InvalidInputError, match="outside the employment"):
        period(employment, 1, facts=replace(RESIDENT_ALGHERO, events=(event,)))


@_SETTINGS
@given(first=st.integers(5, 20), length=st.integers(1, 5), overlap=st.integers(0, 4))
def test_a_paternity_day_is_paid_once(first: int, length: int, overlap: int) -> None:
    """Two events sharing a day are refused, however long and wherever."""
    days = [date(2026, 1, d) for d in range(first, first + length)]
    other = [
        date(2026, 1, d)
        for d in range(
            first + length - 1 - min(overlap, length - 1), first + length + 2
        )
    ]
    with pytest.raises(InvalidInputError, match="paternity event"):
        period(
            commercio_l4(),
            1,
            facts=replace(
                RESIDENT_ALGHERO,
                events=(
                    PaternityLeaveEvent(tuple(days)),
                    PaternityLeaveEvent(tuple(other), days_taken_before=len(days)),
                ),
            ),
        )
