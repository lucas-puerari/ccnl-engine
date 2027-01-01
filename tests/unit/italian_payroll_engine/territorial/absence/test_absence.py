"""Days of absence the ERT of the CCRL Veneto panificazione loses, 1/26 each."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.absence.insured.permit.inputs import (
    DisabilityPermitEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.territorial.absence.rules import (
    MATERNITY_WORKED_MONTHS,
    daily_hours,
    deducted_days,
    less_absences,
)

#: March 2026: Sundays 1, 8, 15, 22, 29; 26 days Monday to Saturday.
_MARCH = date(2026, 3, 1)
#: A day of a 40-hour week on six days.
_DAY_40 = Decimal(40) / 6


def _bare(cls: type, **fields: Any) -> Any:  # noqa: ANN401
    """Return an event of ``cls`` with ``fields``, its checks skipped.

    Returns:
        The event; the days counted read only these fields.
    """
    event: Any = object.__new__(cls)
    for name, value in fields.items():
        object.__setattr__(event, name, value)  # noqa: PLC2801
    return event


def _days(*events: object, hours: Decimal | None = _DAY_40) -> Decimal:
    return deducted_days(events, _MARCH, hours)


def _ferie(day: int, days: str) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 3, day), "ferie", Decimal(days))  # type: ignore[arg-type]


def _rol(day: int, hours: str) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 3, day), "rol", Decimal(hours))  # type: ignore[arg-type]


def _sickness(first: int, last: int) -> Any:  # noqa: ANN401
    return _bare(
        SicknessEpisode, started_on=date(2026, 3, first), ended_on=date(2026, 3, last)
    )


def test_the_daily_hours_of_the_worker() -> None:
    """Weekly hours over six; else the CCNL divisor over 26; else unknown."""
    assert daily_hours(Decimal(40), Decimal(173)) == _DAY_40
    assert daily_hours(Decimal(20), None) == Decimal(20) / 6
    assert daily_hours(None, Decimal(173)) == Decimal(173) / 26
    assert daily_hours(None, None) is None


def test_ferie_count_their_working_days() -> None:
    """Three days from Friday 6: Friday, Saturday, Monday; half a day is half."""
    assert _days(_ferie(6, "3")) == 3
    assert _days(_ferie(9, "0.5")) == Decimal("0.5")
    assert _days(_ferie(9, "1.5")) == Decimal("1.5")


def test_ferie_past_the_month_end_stop_at_it() -> None:
    """Five days from Monday 30 March: two in March."""
    assert _days(_ferie(30, "5")) == 2


def test_a_permit_in_hours_is_a_share_of_the_day() -> None:
    """Four hours of ROL, 40 h a week: 4 / (40/6) = 0.6 day."""
    assert _days(_rol(9, "4")) == Decimal(4) / _DAY_40
    assert _days(_rol(9, "4"), _rol(9, "4")) == 1


def test_a_permit_without_daily_hours_is_a_day() -> None:
    """No daily hours known: the permit takes the whole date."""
    assert _days(_rol(9, "4"), hours=None) == 1


def test_a_permit_on_a_day_absent_in_full_adds_nothing() -> None:
    """Sickness on 9 March and ROL on 9 March: one day."""
    assert _days(_sickness(9, 9), _rol(9, "4")) == 1


def test_each_date_counts_once() -> None:
    """An episode 9-11 and a sick leave of 3 days from 9: three days."""
    sick = _bare(SickLeaveEvent, event_date=date(2026, 3, 9), sick_days=3)
    assert _days(_sickness(9, 11), sick) == 3
    assert _days(_sickness(9, 11), _ferie(10, "1")) == 3


def test_a_leave_of_another_month_is_not_counted() -> None:
    """Ferie and a sick leave of April leave March whole."""
    april = date(2026, 4, 1)
    ferie = LeaveTakenEvent(april, "ferie", Decimal(3))  # type: ignore[arg-type]
    sick = _bare(SickLeaveEvent, event_date=april, sick_days=2)
    assert _days(ferie, sick) == 0


def test_a_sick_leave_counts_its_working_days() -> None:
    """Three sick days from Saturday 7: Saturday 7, Monday 9, Tuesday 10."""
    sick = _bare(SickLeaveEvent, event_date=date(2026, 3, 7), sick_days=3)
    assert _days(sick) == 3
    assert _days(sick, _ferie(9, "1")) == 3


@pytest.mark.parametrize(
    "cls", [SicknessEpisode, ParentalLeaveEvent, ExtraordinaryLeaveEvent]
)
def test_a_span_counts_mondays_to_saturdays_in_the_month(cls: type) -> None:
    """27 February to 3 March: Monday 2 and Tuesday 3 March (Sunday 1 out)."""
    event = _bare(cls, started_on=date(2026, 2, 27), ended_on=date(2026, 3, 3))
    assert _days(event) == 2


def test_an_unpaid_absence_of_days_or_of_hours() -> None:
    """A range, a day of working days, and two hours of one day."""
    week = AbsenceEvent(
        date(2026, 3, 9), Decimal(48), Decimal(10), end_date=date(2026, 3, 15)
    )
    assert _days(week) == 6
    day = AbsenceEvent(date(2026, 3, 9), Decimal(8), Decimal(10), working_days=1)
    assert _days(day) == 1
    two = AbsenceEvent(date(2026, 3, 9), Decimal(2), Decimal(10))
    assert _days(two) == Decimal(2) / _DAY_40


def test_the_first_five_months_of_maternity_count_as_worked() -> None:
    """From 4 October deducted from 4 March; from 1 October all March."""
    assert MATERNITY_WORKED_MONTHS == 5
    assert _days(MaternityLeaveEvent(date(2025, 10, 4), date(2026, 3, 31))) == 24
    assert _days(MaternityLeaveEvent(date(2025, 10, 1), date(2026, 3, 31))) == 26
    assert _days(MaternityLeaveEvent(date(2026, 1, 15), date(2026, 3, 31))) == 0


def test_a_maternity_start_at_month_end_is_clamped() -> None:
    """31 October plus five months is 31 March: the last day of the month."""
    event = MaternityLeaveEvent(date(2025, 10, 31), date(2026, 3, 31))
    assert _days(event) == 1


def test_a_date_counted_as_worked_wins_over_any_absence() -> None:
    """Injury 9-14, L. 104 on 16 and hours on 17, early maternity: none."""
    injury = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 14))
    permit = _bare(
        DisabilityPermitEvent,
        days=(date(2026, 3, 16),),
        hours=(LeaveHours(date(2026, 3, 17), Decimal(2)),),
        kind=InsuredPermitKind.DISABILITY,
    )
    maternity = MaternityLeaveEvent(date(2026, 3, 18), date(2026, 3, 20))
    absent = (_sickness(9, 20), _rol(17, "4"))
    assert _days(*absent) == 11
    assert _days(injury, permit, maternity, *absent) == 0
    assert _days(injury, permit, object()) == 0


def test_paternity_and_hourly_leaves() -> None:
    """Paternity in days; nursing rest and hourly parental leave in hours."""
    paternity = _bare(
        PaternityLeaveEvent,
        days=(date(2026, 3, 2), date(2026, 3, 3), date(2026, 4, 1)),
    )
    nursing = _bare(
        NursingRestEvent,
        hours=(
            LeaveHours(date(2026, 3, 4), Decimal(1)),
            LeaveHours(date(2026, 3, 4), Decimal(1)),
        ),
    )
    parental = _bare(
        HourlyParentalLeaveEvent, hours=(LeaveHours(date(2026, 3, 5), Decimal(8)),)
    )
    assert _days(paternity) == 2
    assert _days(nursing) == Decimal(2) / _DAY_40
    assert _days(parental) == 1
    assert _days(paternity, nursing, parental) == 3 + Decimal(2) / _DAY_40


def _series(value: str | None) -> TimeSeries:
    if value is None:
        periods: list[dict[str, Any]] = [
            {"valid_from": "2026-01-01", "valid_until": None, "gap_kind": "missing"}
        ]
    else:
        periods = [
            {"valid_from": "2026-01-01", "valid_until": "2026-03-01", "value": "16.42"},
            {"valid_from": "2026-03-01", "valid_until": None, "value": value},
        ]
    return TimeSeries.model_validate({"periods": periods})


def test_each_day_takes_a_26th_rounded_to_the_cent() -> None:
    """16.42 x 23/26 = 14.5254, 14.53; 16.42 x 25.4/26 = 16.0411, 16.04."""
    reduced = less_absences(26, _series("16.42"), Decimal(3))
    assert [p.value for p in reduced.periods] == [Decimal("14.53"), Decimal("14.53")]
    rol = less_absences(26, _series("16.42"), Decimal("0.6"))
    assert {p.value for p in rol.periods} == {Decimal("16.04")}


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
    (period,) = less_absences(26, _series(None), Decimal(3)).periods
    assert period.value is None


def test_a_medical_permit_and_a_marriage_leave_are_not_worked() -> None:
    """Three days of marriage leave; six medical hours of an eight-hour day."""
    marriage = _bare(
        DisabilityPermitEvent,
        days=tuple(date(2026, 3, day) for day in (16, 17, 18)),
        hours=(),
        kind=InsuredPermitKind.MARRIAGE,
    )
    medical = _bare(
        DisabilityPermitEvent,
        days=(),
        hours=(LeaveHours(date(2026, 3, 19), Decimal(6)),),
        kind=InsuredPermitKind.MEDICAL,
    )
    assert _days(marriage) == 3
    assert _days(medical) == Decimal(6) / _DAY_40
