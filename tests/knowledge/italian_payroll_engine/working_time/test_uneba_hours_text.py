"""UNEBA: part time, premiums, holidays, on call, bank of hours and absences.

CCNL UNEBA 2023-2025, signed text (sha256
5d70e03494dc0a1cdacd1b9f68d0faaf89c87809c41fe9cfa446f76c41f13cbc), PDF pages.
Level 4S, no increment, from March 2026: 1,542.86 a month, 9.407683 an hour
over 164 and 59.3408 a day over 26 (art. 42, p. 52).

- Art. 53 (p. 60): night in shift 20%, night not planned 25%, Sunday and holiday
  15%, "festivo-notturno" 25%.  Eight hours: 15.05, 18.82, 11.29, 18.82.  A
  Sunday night is read as festive (declared).
- Art. 54 (pp. 60-61): a holiday worked with no rest set aside pays the hours
  "maggiorate" as art. 52 c), 50%: 112.89 for eight; at night 60%, 120.42
  (declared).
- Art. 54: a holiday on a Sunday "un ulteriore importo", a day: 59.34, whatever
  the weekly rest day.  On a rest day other than the Sunday "un giorno di riposo
  retribuito" goes to the bank: nothing is paid and the run says so.
- Art. 21 G and H (pp. 32-33), a part time of 19 hours of 38, the same hour: ten
  hours at 36%, 127.94, "comprensiva" of the TFR; hours moved 6%, 5.64.
- Arts. 52 and 66 (pp. 60, 73): ten hours banked pay their 25%, 23.52, or 36%,
  33.87; those left of a year are paid by the next 30 June, 9.41 each, with the
  hours of ROL left (art. 50, p. 59).
- Art. 56 (pp. 62-63): 1.00 an hour on call, turns from 4 to 12 hours; 20.66 a
  passive night.  Art. 57 (p. 63): 6.00 a recall, the hours as overtime.
- Art. 71 (p. 77): an absence loses its hours: two are 18.82.
- Art. 76 (p. 81): overtime out of the TFR, "indennità non continuative" out.
  Quota = pay / 13.5 less 0.50% of the pay rounded to the euro: 114.29 - 7.72.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    LeaveBucket,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    Weekday,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodFacts
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("uneba-uneba")

_DAY, _SUNDAY = date(2026, 3, 10), date(2026, 3, 8)
_EIGHT, _TEN = Decimal(8), Decimal(10)
_RECALL = "richiamo_in_servizio"


def _run(
    *events: WorkEvent,
    month: int = 3,
    part_time: bool = False,
    facts: PeriodFacts | None = None,
    **worker: object,
) -> PeriodResult:
    fields: dict[str, object] = {
        "ccnl_id": "uneba-uneba",
        "level_code": "4S",
        "employment_period": EmploymentPeriod(date(2024, 3, 1)),
    }
    if part_time:
        fields["weekly_hours"] = WeeklyHours(Decimal(19))
        fields["full_time_weekly_hours"] = WeeklyHours(Decimal(38))
    fields |= worker
    return commercio_run(*events, month=month, facts=facts, **fields)  # type: ignore[arg-type]


def _paid(event: WorkEvent, *, part_time: bool = False) -> Decimal:
    worked, alone = _run(event, part_time=part_time), _run(part_time=part_time)
    return worked.period_gross - alone.period_gross


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT), "15.05"),
        (NightShiftEvent(_DAY, hours=_EIGHT), "18.82"),
        (
            HolidayWorkEvent(_SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.SUNDAY),
            "11.29",
        ),
        (
            HolidayWorkEvent(_SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.NIGHT_SUNDAY),
            "18.82",
        ),
    ],
    ids=["night-in-shift", "night-unplanned", "sunday", "sunday-night"],
)
def test_the_ordinary_hours_with_a_premium(event: WorkEvent, pay: str) -> None:
    """Eight hours the month already pays."""
    assert _paid(event) == Decimal(pay)


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "11.29"),
        (HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST, "18.82"),
        (HolidayWorkKind.HOLIDAY, "112.89"),
        (HolidayWorkKind.NIGHT_HOLIDAY, "120.42"),
    ],
    ids=["rest", "night-rest", "no-rest", "night-no-rest"],
)
def test_a_holiday_worked(kind: HolidayWorkKind, pay: str) -> None:
    """Eight hours: the premium alone with a rest, the hours too without one."""
    assert _paid(HolidayWorkEvent(_DAY, hours=_EIGHT, kind=kind)) == Decimal(pay)


@pytest.mark.parametrize(
    ("month", "rest", "gross", "banked"),
    [
        (11, Weekday.SUNDAY, "1602.20", []),
        (11, Weekday.WEDNESDAY, "1602.20", []),
        (5, Weekday.SUNDAY, "1542.86", []),
        (5, Weekday.FRIDAY, "1542.86", ["2026-05-01"]),
        (10, Weekday.SUNDAY, "1542.86", []),
    ],
    ids=["sunday", "sunday-rest-in-week", "weekday", "rest-day", "4-october"],
)
def test_a_holiday_on_a_day_of_rest(
    month: int, rest: Weekday, gross: str, banked: list[str]
) -> None:
    """1 November on a Sunday, 1 May on a Friday; 4 October is not listed."""
    result = _run(month=month, weekly_rest_day=rest)
    notices = [i for i in result.issues if i.code == "holiday_rest_day_banked"]

    assert result.period_gross == Decimal(gross)
    assert [i.message.split()[9].strip(",") for i in notices] == banked


@pytest.mark.parametrize(
    ("kind", "banked", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, False, "127.94"),
        (OvertimeKind.SUPPLEMENTARY, True, "33.87"),
        (OvertimeKind.ELASTIC_PLACEMENT, False, "5.64"),
        (OvertimeKind.ELASTIC_INCREASE, False, "127.94"),
        (OvertimeKind.WEEKDAY, False, "117.60"),
    ],
    ids=["supplementary", "supplementary-banked", "moved", "added", "overtime"],
)
def test_the_hours_of_a_part_time(kind: OvertimeKind, banked: bool, pay: str) -> None:
    """Ten hours at the hour of the full time; the month is half, 771.43."""
    event = OvertimeEvent(_DAY, _TEN, kind=kind, banked=banked)

    assert _run(part_time=True).period_gross == Decimal("771.43")
    assert _paid(event, part_time=True) == Decimal(pay)


def test_the_premium_of_a_banked_overtime_hour() -> None:
    """23.52 at once, the ten hours in the account."""
    result = _run(OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.WEEKDAY, banked=True))
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)

    assert result.period_gross == Decimal("1566.38")
    assert bank.accrued == _TEN


@pytest.mark.parametrize(
    ("month", "rol", "bank"),
    [(5, [], []), (6, ["72.06"], ["56.45"])],
    ids=["may", "june"],
)
def test_the_hours_of_the_year_before_are_paid_in_june(
    month: int, rol: list[str], bank: list[str]
) -> None:
    """57.66 hours of ROL less 50 are 7.66, 72.06; six in the bank, 56.45.

    The hours of 2026 stay.  A balance is in twelfths.
    """
    opening = fresh_tax_year(
        2026,
        leave_balances=(
            LeaveBalance(LeaveBucket.ROL, 2025, Decimal("691.92"), Decimal(600)),
            LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(120), Decimal(48)),
            LeaveBalance(LeaveBucket.BANCA_ORE, 2026, Decimal(36), Decimal(0)),
        ),
    )
    result = _run(month=month, opening=opening)

    assert amounts(result, "leave_rol") == [Decimal(i) for i in rol]
    assert amounts(result, "leave_banca_ore") == [Decimal(i) for i in bank]


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(4)), "4.00"),
        (StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12)), "12.00"),
        (StandbyEvent(_DAY, StandbyKind.NIGHT, Decimal(3)), "61.98"),
        (OvertimeEvent(_DAY, Decimal(1), kind=OvertimeKind.NIGHT), "13.17"),
        (
            ShiftWorkEvent(_DAY, shifts=2, kind=ShiftKind.DAY, service=_RECALL),
            "12.00",
        ),
    ],
    ids=["4-hours", "12-hours", "3-nights", "active-night", "2-recalls"],
)
def test_on_call_and_recalled(event: WorkEvent, pay: str) -> None:
    """The hours of a call are overtime: one at night, 9.4077 x 1.40."""
    assert _paid(event) == Decimal(pay)


def test_a_turn_on_call_is_of_four_hours_at_least() -> None:
    """Three hours are not a turn of the contract."""
    with pytest.raises(MissingRuleError, match="permitted turn duration"):
        _run(StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(3)))


def test_a_day_shift_without_the_recall_has_no_premium() -> None:
    """Art. 53 has no line for the shifts by day."""
    with pytest.raises(InvalidInputError, match="does not state it"):
        _run(ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.DAY))


@pytest.mark.parametrize(
    ("hours", "days", "lost"),
    [("2", None, "18.82"), ("7.6", 1, "59.34"), ("7.6", None, "71.50")],
    ids=["delay", "day", "day-in-hours"],
)
def test_an_absence_loses_its_pay(hours: str, days: int | None, lost: str) -> None:
    """Hours at 1/164, a stated working day at 1/26."""
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=_DAY,
        working_days=days,
        suspends_accrual=False,
        no_pay_due=False,
    )
    assert _run(absence).unpaid_absence_deduction == Decimal(lost)


@pytest.mark.parametrize(
    ("event", "quota"),
    [
        (None, "106.57"),
        (
            OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.WEEKDAY, non_occasional=True),
            "105.99",
        ),
        (
            HolidayWorkEvent(
                _SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.SUNDAY, regular=True
            ),
            "107.35",
        ),
        (
            HolidayWorkEvent(_SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.SUNDAY),
            "106.52",
        ),
        (ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT), "107.61"),
        (
            ShiftWorkEvent(_DAY, shifts=1, kind=ShiftKind.DAY, service=_RECALL),
            "106.54",
        ),
        (StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12)), "107.39"),
    ],
    ids=["pay", "overtime", "sunday", "one-sunday", "shift", "recall", "on-call"],
)
def test_what_enters_the_tfr(event: WorkEvent | None, quota: str) -> None:
    """Continuous premiums and the on call are in; overtime is out always."""
    events = () if event is None else (event,)
    assert tfr_quota(_run(*events)) == Decimal(quota)
