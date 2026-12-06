"""Days of absence the ERT of the CCRL Veneto panificazione loses, 1/26 each."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from ccnl_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.hours.inputs import LeaveHours
from ccnl_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    WorkInjuryEvent,
)
from ccnl_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.absence.insured.permit.inputs import DisabilityPermitEvent
from ccnl_engine.absence.insured.rest.inputs import NursingRestEvent
from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.territorial.absence import (
    MATERNITY_WORKED_MONTHS,
    deducted_days,
    less_absences,
)

#: March 2026: Sunday 1, 8, 15, 22, 29; 26 days Monday to Saturday.
_MARCH = date(2026, 3, 1)


def _bare(cls: type, **fields: Any) -> Any:  # noqa: ANN401
    """Return an event of ``cls`` with ``fields``, its checks skipped.

    Returns:
        The event; the days counted read only these fields.
    """
    event: Any = object.__new__(cls)
    for name, value in fields.items():
        object.__setattr__(event, name, value)  # noqa: PLC2801
    return event


def _days(*events: object) -> Decimal:
    return deducted_days(events, _MARCH)


def test_ferie_count_their_working_days() -> None:
    """Three days of ferie are three days; half a day is half."""
    assert _days(LeaveTakenEvent(date(2026, 3, 9), "ferie", Decimal(3))) == 3  # type: ignore[arg-type]
    half = LeaveTakenEvent(date(2026, 3, 9), "ferie", Decimal("0.5"))  # type: ignore[arg-type]
    assert _days(half) == Decimal("0.5")


def test_a_permit_in_hours_is_one_day() -> None:
    """Four hours of ROL on one day: one day."""
    assert _days(LeaveTakenEvent(date(2026, 3, 9), "rol", Decimal(4))) == 1  # type: ignore[arg-type]


def test_a_leave_of_another_month_is_not_counted() -> None:
    """Ferie and a sick leave of April leave March whole."""
    april = date(2026, 4, 1)
    ferie = LeaveTakenEvent(april, "ferie", Decimal(3))  # type: ignore[arg-type]
    sick = _bare(SickLeaveEvent, event_date=april, sick_days=2)
    assert _days(ferie, sick) == 0


def test_a_sick_leave_counts_its_sick_days() -> None:
    """A sick leave of three days in March."""
    assert _days(_bare(SickLeaveEvent, event_date=date(2026, 3, 2), sick_days=3)) == 3


@pytest.mark.parametrize(
    "cls", [SicknessEpisode, ParentalLeaveEvent, ExtraordinaryLeaveEvent]
)
def test_a_span_counts_mondays_to_saturdays_in_the_month(cls: type) -> None:
    """27 February to 3 March: Monday 2 and Tuesday 3 March (Sunday 1 out)."""
    event = _bare(cls, started_on=date(2026, 2, 27), ended_on=date(2026, 3, 3))
    assert _days(event) == 2


def test_an_unpaid_absence_counts_its_days() -> None:
    """One day, and Monday 9 to Sunday 15 March: six days."""
    one = AbsenceEvent(date(2026, 3, 9), Decimal(8), Decimal(10))
    assert _days(one) == 1
    week = AbsenceEvent(
        date(2026, 3, 9), Decimal(48), Decimal(10), end_date=date(2026, 3, 15)
    )
    assert _days(week) == 6


def test_the_first_five_months_of_maternity_count_as_worked() -> None:
    """From 4 October 2025 deducted from 4 March; from 1 October all March."""
    assert MATERNITY_WORKED_MONTHS == 5
    partly = MaternityLeaveEvent(date(2025, 10, 4), date(2026, 3, 31))
    assert _days(partly) == 24
    deducted = MaternityLeaveEvent(date(2025, 10, 1), date(2026, 3, 31))
    assert _days(deducted) == 26
    young = MaternityLeaveEvent(date(2026, 1, 15), date(2026, 3, 31))
    assert _days(young) == 0


def test_a_maternity_start_at_month_end_is_clamped() -> None:
    """31 October plus five months is 31 March: the last day of the month."""
    event = MaternityLeaveEvent(date(2025, 10, 31), date(2026, 3, 31))
    assert _days(event) == 1


def test_counted_as_worked_or_worked_events_take_nothing() -> None:
    """INAIL injury, L. 104 permits and an unknown event are not deducted."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 31))
    permit = _bare(DisabilityPermitEvent, days=(date(2026, 3, 2),), hours=())
    assert _days(injury, permit, object()) == 0


def test_paternity_and_hourly_leaves_count_their_dates() -> None:
    """Distinct dates of March: two of paternity, two of nursing rest."""
    paternity = _bare(
        PaternityLeaveEvent,
        days=(date(2026, 3, 2), date(2026, 3, 3), date(2026, 4, 1)),
    )
    hours = (
        LeaveHours(date(2026, 3, 4), Decimal(1)),
        LeaveHours(date(2026, 3, 4), Decimal(1)),
        LeaveHours(date(2026, 3, 5), Decimal(2)),
    )
    nursing = _bare(NursingRestEvent, hours=hours)
    parental = _bare(HourlyParentalLeaveEvent, hours=hours[:1])
    assert _days(paternity) == 2
    assert _days(nursing) == 2
    assert _days(parental) == 1
    assert _days(paternity, nursing, parental) == 5


def _series(value: str | None) -> TimeSeries:
    return TimeSeries.model_validate({
        "periods": [
            {"valid_from": "2026-01-01", "valid_until": "2026-03-01", "value": "16.42"},
            {"valid_from": "2026-03-01", "valid_until": None, "value": value},
        ]
        if value is not None
        else [{"valid_from": "2026-01-01", "valid_until": None, "gap_kind": "missing"}]
    })


def test_each_day_takes_a_26th_rounded_to_the_cent() -> None:
    """16.42 x 23/26 = 14.5254, 14.53; every period of the series."""
    reduced = less_absences(26, _series("16.42"), Decimal(3))
    assert [p.value for p in reduced.periods] == [Decimal("14.53"), Decimal("14.53")]


def test_more_days_than_the_divisor_floor_at_zero() -> None:
    """27 days of absence leave nothing, never a negative amount."""
    reduced = less_absences(26, _series("16.42"), Decimal(27))
    assert {p.value for p in reduced.periods} == {Decimal("0.00")}


def test_no_divisor_or_no_absence_keeps_the_series() -> None:
    """An element paid whole, or a month without absence: the same series."""
    series = _series("16.42")
    assert less_absences(None, series, Decimal(3)) is series
    assert less_absences(26, series, Decimal(0)) is series


def test_a_gap_stays_a_gap() -> None:
    """A period without value is kept as it is."""
    gap = _series(None)
    (period,) = less_absences(26, gap, Decimal(3)).periods
    assert period.value is None
