"""Edilizia ANCE impiegati: overtime, night, holidays, Saturday, part time.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages.
Level 3, March 2026, no increments: 1,982.05 a month with the EDR, 11.4569 an
hour over 173 (art. 44, p. 43).

- Art. 54 (p. 46), on the elements 1-5, 8 and 9 of art. 44.  Ten hours of
  overtime, 114.57 and the maggiorazione: day 35% 154.67, night 47% 168.42,
  festive 55% 177.58, festive night 70% 194.77.  Eight ordinary hours: night
  34% 31.16, night in periodic shifts 10% 9.17; on a holiday the hours are due
  too, 91.66: 45% 132.90, at night 50% 137.49.
- Art. 54, a sudden call after the worker has left: "in aggiunta" to the
  overtime two hours "a regime normale" by day, 22.91, and three at night, 34.37.
- Art. 43 (p. 42): the ordinary week split on six days pays the Saturday 8% on
  the elements 1-5, 7 and 8, without the EDR: 1,971.72 / 173 x 8 x 8% = 7.29.
  With the indennità of art. 47 (point 7), 25% of 1,971.72: 9.12.
- Art. 78 (pp. 69-70), a part time of 20 hours, ten hours: supplementary and
  added by an elastic clause 20%, 137.48; moved by a flexible clause 10% alone,
  11.46.  The supplementary pay "non avrà incidenza sul TFR".
- Art. 61 (p. 50) and art. 43-bis (p. 43): a holiday on a Sunday pays the month
  over 25, 79.28, and so does every November for the 4th.  November 2026 has 1
  November on a Sunday: two.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    CallBackEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2025, 9, 1)
_DAY = date(2026, 3, 10)
_EIGHT, _TEN = Decimal(8), Decimal(10)


def _run(
    *events: WorkEvent,
    month: int = 3,
    roles: frozenset[str] = frozenset(),
    part_time: bool = False,
    ccnl_id: str = "edilizia-ance-impiegati",
) -> PeriodResult:
    full = WeeklyHours(Decimal(40))
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                roles=roles,
                full_time_week_days=5,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(20)) if part_time else None,
                full_time_weekly_hours=full if part_time else None,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _added(event: WorkEvent, **run: object) -> Decimal:
    """Return what ``event`` adds to the gross of the month.

    Returns:
        The gross with it less the gross without.
    """
    plain = _run(**run)  # type: ignore[arg-type]
    return _run(event, **run).period_gross - plain.period_gross  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.WEEKDAY, "154.67"),
        (OvertimeKind.NIGHT, "168.42"),
        (OvertimeKind.HOLIDAY, "177.58"),
        (OvertimeKind.NIGHT_HOLIDAY, "194.77"),
    ],
    ids=["day", "night", "festive", "festive-night"],
)
def test_the_overtime_of_art_54(kind: OvertimeKind, pay: str) -> None:
    """The hour and 35%, 47%, 55% or 70%."""
    assert _added(OvertimeEvent(_DAY, _TEN, kind=kind)) == Decimal(pay)


@pytest.mark.parametrize(
    ("at_night", "pay"), [(False, "22.91"), (True, "34.37")], ids=["day", "night"]
)
def test_a_sudden_call_after_the_hours(at_night: bool, pay: str) -> None:
    """Two or three normal hours, out of the TFR as an occasional overtime.

    The quota of the TFR moves by the 0.50% of the INPS base alone.
    """
    call = CallBackEvent(_DAY, at_night=at_night)

    assert _added(call) == Decimal(pay)
    contribution = Decimal(pay) * Decimal("0.005")
    lowered = tfr_quota(_run()) - tfr_quota(_run(call))
    assert abs(lowered - contribution) < Decimal("0.01")


def test_a_ccnl_without_the_clause_refuses_the_call() -> None:
    """Nothing is paid in silence for a clause the CCNL does not have."""
    with pytest.raises(InvalidInputError, match="no rule for a call"):
        _run(CallBackEvent(_DAY), ccnl_id="commercio-confcommercio")


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (NightShiftEvent(_DAY, hours=_EIGHT), "31.16"),
        (ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT), "9.17"),
        (HolidayWorkEvent(_DAY, hours=_EIGHT), "132.90"),
        (
            HolidayWorkEvent(
                _DAY,
                hours=_EIGHT,
                kind=HolidayWorkKind.NIGHT_HOLIDAY,
                in_periodic_shift=False,
            ),
            "137.49",
        ),
    ],
    ids=["night", "night-shift", "festive", "festive-night"],
)
def test_the_ordinary_hours_of_art_54(event: WorkEvent, pay: str) -> None:
    """34% and 10% alone; 45% and 50% with the hours of the holiday."""
    assert _added(event) == Decimal(pay)


@pytest.mark.parametrize(
    ("roles", "pay"),
    [(frozenset(), "7.29"), ({"direttivo_senza_limitazione_orario"}, "9.12")],
    ids=["plain", "art-47"],
)
def test_the_saturday_of_a_six_day_week(roles: frozenset[str], pay: str) -> None:
    """8% without the EDR, with the indennità of art. 47."""
    saturday = HolidayWorkEvent(
        date(2026, 3, 7), hours=_EIGHT, kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    assert _added(saturday, roles=frozenset(roles)) == Decimal(pay)


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, "137.48"),
        (OvertimeKind.ELASTIC_INCREASE, "137.48"),
        (OvertimeKind.ELASTIC_PLACEMENT, "11.46"),
    ],
    ids=["supplementary", "added", "moved"],
)
def test_the_hours_of_the_part_time(kind: OvertimeKind, pay: str) -> None:
    """20%, 20% and the 10% alone, on the hour of the full time."""
    event = OvertimeEvent(_DAY, _TEN, kind=kind)
    assert _added(event, part_time=True) == Decimal(pay)


def test_the_supplementary_pay_is_out_of_the_tfr() -> None:
    """The quota loses only the 0.50% of the INPS base, 0.69 on 137.48."""
    event = OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.SUPPLEMENTARY)
    plain, more = (
        sum(
            e.amount
            for e in _run(*events, part_time=True).ledger_entries
            if e.account == "tfr_accrual"
        )
        for events in ((), (event,))
    )
    assert plain - more == Decimal("0.69")


def test_november_pays_the_fourth_and_the_sunday() -> None:
    """1/25 for 4 November and 1/25 for 1 November 2026, a Sunday."""
    quotas = [
        i.amount
        for i in _run(month=11).pay_items
        if i.item_id.startswith(("sunday_holiday_", "ex_november_fourth_"))
    ]
    assert quotas == [Decimal("79.28")] * 2
