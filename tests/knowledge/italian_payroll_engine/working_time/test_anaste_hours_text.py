"""ANASTE: part time, premiums, holidays, bank of hours, ferie and absences.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF
pages; the CCNL 2023-2025 has the same words.  Level 4, no increment, March
2026: 1,562.10 a month, 9.525 an hour over 164, 60.0808 a day over 26 (art. 68,
p. 63); from October 1,602.10, 61.6192 a day.

- Art. 78 (p. 67): night in turn 20%, not planned 25%, Sunday and holiday 15%,
  at night 25%.  Eight hours: 15.24, 19.05, 11.43, 19.05.
- Art. 55 (p. 55): a holiday worked gives a further rest; without it, "un importo
  corrispondente alle ore lavorate", 76.20 for eight: 87.63, at night 95.25.
- Art. 55 cc. 5, 6 and 9: a day more for a holiday on a Sunday and for 4
  November, kept on its first Sunday; on another rest day a rest, no money.  1
  November 2026 is the Sunday of both: twice 61.62 (declared).
- Art. 44 (p. 48), a part time of 19 hours of 38, ten hours at the same hour:
  15% supplementary, 109.54; 8% elastic, 102.87; both "comprensiva" of the TFR.
- Art. 77 c. 8 (p. 67): ten hours banked pay the premium alone, 23.81.  Art. 41
  c. 3 (p. 46): what is left of a year is paid by 30 June, 9.525 each.
- Art. 40 (p. 45): 26 hours of ROL, "ridotte, proporzionalmente" in part time.
- Art. 56 (p. 56): 26 days of ferie by twelfths, "pari o superiori a 15 giorni".
- Art. 88 (p. 72): an absence loses its hours: two are 19.05.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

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
)
from italian_payroll_engine.inputs import LeaveBalance, Weekday
from tests.knowledge.italian_payroll_engine.anaste_cases import PART_TIME, anaste_run
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")

_DAY, _SUNDAY = date(2026, 3, 10), date(2026, 3, 8)
_EIGHT, _TEN = Decimal(8), Decimal(10)


def _paid(event: WorkEvent, **worker: object) -> Decimal:
    worked, alone = anaste_run(event, **worker), anaste_run(**worker)  # type: ignore[arg-type]
    return worked.period_gross - alone.period_gross


def _accrued(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    (balance,) = (b for b in result.leave_balances if b.bucket is bucket)
    return balance.accrued_twelfths


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT), "15.24"),
        (NightShiftEvent(_DAY, hours=_EIGHT), "19.05"),
        (
            HolidayWorkEvent(_SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.SUNDAY),
            "11.43",
        ),
        (
            HolidayWorkEvent(_SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.NIGHT_SUNDAY),
            "19.05",
        ),
    ],
    ids=["night-in-turn", "night-unplanned", "sunday", "sunday-night"],
)
def test_the_ordinary_hours_with_a_premium(event: WorkEvent, pay: str) -> None:
    """Eight hours the month already pays."""
    assert _paid(event) == Decimal(pay)


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "11.43"),
        (HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST, "19.05"),
        (HolidayWorkKind.HOLIDAY, "87.63"),
        (HolidayWorkKind.NIGHT_HOLIDAY, "95.25"),
    ],
    ids=["rest", "night-rest", "no-rest", "night-no-rest"],
)
def test_a_holiday_worked(kind: HolidayWorkKind, pay: str) -> None:
    """The premium alone with a further rest, the hours too without one."""
    assert _paid(HolidayWorkEvent(_DAY, hours=_EIGHT, kind=kind)) == Decimal(pay)


@pytest.mark.parametrize(
    ("month", "rest", "gross", "banked"),
    [
        (11, Weekday.SUNDAY, "1725.34", []),
        (11, Weekday.WEDNESDAY, "1725.34", []),
        (5, Weekday.SUNDAY, "1562.10", []),
        (5, Weekday.FRIDAY, "1562.10", ["2026-05-01"]),
        (4, Weekday.MONDAY, "1562.10", ["2026-04-06"]),
        (10, Weekday.SUNDAY, "1602.10", []),
    ],
    ids=["sunday", "sunday-rest-in-week", "weekday", "friday", "easter", "4-october"],
)
def test_a_holiday_on_a_day_of_rest(
    month: int, rest: Weekday, gross: str, banked: list[str]
) -> None:
    """4 November 2026, a Wednesday, is kept on the Sunday before."""
    result = anaste_run(month=month, weekly_rest_day=rest)
    notices = [i for i in result.issues if i.code == "holiday_rest_day_banked"]

    assert result.period_gross == Decimal(gross)
    assert [i.message.split()[9].strip(",") for i in notices] == banked


@pytest.mark.parametrize(
    ("kind", "banked", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, False, "109.54"),
        (OvertimeKind.SUPPLEMENTARY, True, "14.29"),
        (OvertimeKind.ELASTIC_INCREASE, False, "102.87"),
        (OvertimeKind.WEEKDAY, False, "119.06"),
    ],
    ids=["supplementary", "supplementary-banked", "added", "overtime"],
)
def test_the_hours_of_a_part_time(kind: OvertimeKind, banked: bool, pay: str) -> None:
    """Ten hours at the hour of the full time; the month is half, 781.05."""
    event = OvertimeEvent(_DAY, _TEN, kind=kind, banked=banked)

    assert anaste_run(**PART_TIME).period_gross == Decimal("781.05")  # type: ignore[arg-type]
    assert _paid(event, **PART_TIME) == Decimal(pay)


def test_supplementary_hours_at_night() -> None:
    """Art. 44 c. 6: ten hours at 1562.10 / 164 = 9.525 each.

    At 25% instead of 15%, 10 x 9.525 x 1.25 = 119.0625,
    rounded to 119.06; banked, 10 x 9.525 x 0.25 = 23.8125,
    rounded to 23.81. The part-time monthly base stays 781.05.
    """
    assert _paid(
        OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.SUPPLEMENTARY_NIGHT),
        **PART_TIME,
    ) == Decimal("119.06")
    assert _paid(
        OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.SUPPLEMENTARY_NIGHT, banked=True),
        **PART_TIME,
    ) == Decimal("23.81")


def test_the_supplementary_hours_of_a_holiday() -> None:
    """Art. 44 c. 6: "alle sole maggiorazioni previste dall'art. 78", not 15% more."""
    event = HolidayWorkEvent(_DAY, hours=_EIGHT, kind=HolidayWorkKind.HOLIDAY)

    assert _paid(event, **PART_TIME) == Decimal("87.63")


def test_the_premium_of_a_banked_overtime_hour() -> None:
    """23.81 at once, the ten hours in the account."""
    result = anaste_run(
        OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.WEEKDAY, banked=True)
    )

    assert result.period_gross == Decimal("1585.91")
    assert _accrued(result, LeaveBucket.BANCA_ORE) == 12 * _TEN


@pytest.mark.parametrize(
    ("month", "rol", "bank"),
    [(5, [], []), (6, ["57.15"], ["57.15"])],
    ids=["may", "june"],
)
def test_the_hours_of_the_year_before_are_paid_in_june(
    month: int, rol: list[str], bank: list[str]
) -> None:
    """26 hours of ROL less 20, and ten in the bank less four: six each.

    The hours of 2026 stay.  A balance is in twelfths.
    """
    opening = fresh_tax_year(
        2026,
        leave_balances=(
            LeaveBalance(LeaveBucket.ROL, 2025, Decimal(312), Decimal(240)),
            LeaveBalance(LeaveBucket.BANCA_ORE, 2025, Decimal(120), Decimal(48)),
            LeaveBalance(LeaveBucket.BANCA_ORE, 2026, Decimal(36), Decimal(0)),
        ),
    )
    result = anaste_run(month=month, opening=opening)

    assert amounts(result, "leave_rol") == [Decimal(i) for i in rol]
    assert amounts(result, "leave_banca_ore") == [Decimal(i) for i in bank]


@pytest.mark.parametrize(
    ("hired", "worker", "ferie", "rol"),
    [
        (date(2024, 3, 1), {}, 26, 26),
        (date(2026, 3, 17), {}, 26, 26),
        (date(2026, 3, 18), {}, 0, 0),
        (date(2024, 3, 1), PART_TIME, 26, 13),
    ],
    ids=["month", "fifteen-days", "fourteen-days", "part-time"],
)
def test_a_month_of_ferie_and_permits(
    hired: date, worker: dict[str, object], ferie: int, rol: int
) -> None:
    """A balance is in twelfths: 26 days and 26 hours a year."""
    result = anaste_run(hired=hired, **worker)  # type: ignore[arg-type]

    assert _accrued(result, LeaveBucket.FERIE) == ferie
    assert _accrued(result, LeaveBucket.ROL) == rol


@pytest.mark.parametrize(
    ("hours", "days", "lost"),
    [("2", None, "19.05"), ("7.6", 1, "60.08")],
    ids=["delay", "day"],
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
    assert anaste_run(absence).unpaid_absence_deduction == Decimal(lost)
