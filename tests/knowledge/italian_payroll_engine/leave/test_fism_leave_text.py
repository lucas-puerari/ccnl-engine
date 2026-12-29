"""FISM: the ferie, the four days of art. 65, the bank of overtime, the permits.

CCNL of 28 May 2025, read on the page images.  Level VI, 1,659.55 a month to August
2026 and 1,699.55 after: a day is a twenty-sixth, 63.828846 and 65.367308.

- Art. 64 (p. 43): 30 days a year, "dal 1° settembre al 31 agosto", in twelfths of
  2.5 with the fractions of more than fifteen days.  September 2026 is of the leave
  year 2027.
- Art. 65 (pp. 43-44): 4 days a school year, those left paid with August: 4 x 63.83
  = 255.32, half of it on half the hours; 8 twelfths from January 170.21.
- Art. 65: a twenty-sixth more for a holiday on a Sunday, 4 October and 1 November
  2026, and for the 4 November, which the clause moves to a Sunday: October 65.37,
  November 130.73.  The patron saint on Sunday 7 June 2026: 63.83.
- Art. 61 d (p. 42): the overtime rested with its premium, 4 weekday hours are 5 of
  permit; those left in August are paid 5 x 1,659.55 / 139 = 59.70.
- Arts. 7-9 (pp. 7-8), 59 (p. 41), 66 (pp. 44-45), 72 and 73 (p. 48), annex 1 (p. 60):
  permits "retribuiti": the month does not change.
- Art. 78 (pp. 49-50): 150 hours a year to study, 75 on half the hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine import turismo_cases
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.fism_cases import (
    CCNL_ID,
    NO_ROLES,
    balance,
    item,
    items,
    school,
    school_year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("scuole-materne-fism")

_DAY = date(2026, 3, 10)
_FERIE = LeaveBucket.FERIE
_FOUR = "giornate_permesso"


def _accrued(result: PeriodResult, bucket: str, year: int) -> Decimal:
    return balance(result, bucket, year).accrued


def test_the_leave_year_starts_in_september() -> None:
    """20 days from January to August, then ten of the next year."""
    runs = school_year()

    assert _accrued(runs["08-regular"], "ferie", 2026) == 20
    assert _accrued(runs["12-regular"], "ferie", 2026) == 20
    assert _accrued(runs["09-regular"], "ferie", 2027) == Decimal("2.5")
    assert _accrued(runs["12-regular"], "ferie", 2027) == 10


@pytest.mark.parametrize(
    ("hired", "days"),
    [
        (date(2026, 10, 1), "7.5"),
        (date(2026, 10, 16), "7.5"),
        (date(2026, 10, 17), "5"),
    ],
    ids=["october", "sixteen-days", "fifteen-days"],
)
def test_the_year_of_who_is_hired_in_october(hired: date, days: str) -> None:
    """A twelfth for October when it has more than fifteen days."""
    december = school_year(hired=hired)["12-regular"]

    assert _accrued(december, "ferie", 2027) == Decimal(days)


def test_what_is_left_to_who_leaves_in_july() -> None:
    """Seven twelfths: 17.5 days of ferie and 2.33 of permit."""
    july = school_year(ended=date(2026, 7, 31))["07-regular"]

    assert item(july, "leave_ferie") == Decimal("1117.00")
    assert item(july, "leave_giornate_permesso") == Decimal("148.93")


@pytest.mark.parametrize(
    ("hours", "taken", "paid"),
    [(None, 0, "255.32"), (16, 0, "127.66"), (None, 1, "191.49")],
    ids=["full-time", "half-time", "one-taken"],
)
def test_the_days_of_art_65_left_in_august(
    hours: int | None, taken: int, paid: str
) -> None:
    """Eleven twelfths of the four days at 31 July, and the one of August."""
    opening = LeaveBalance(
        LeaveBucket(_FOUR), 2026, Decimal(44), Decimal(12) * Decimal(taken)
    )
    worker = _teacher(hours)
    result = turismo_cases.run(
        "regular",
        8,
        ccnl=CCNL_ID,
        employment=worker,
        opening=fresh_tax_year(2026, leave_balances=(opening,)),
    )

    assert item(result, "leave_giornate_permesso") == Decimal(paid)


def _teacher(hours: int | None) -> dict[str, object]:
    """Return the facts of a teacher of 32 hours, or of ``hours`` of them.

    Returns:
        The fields of the ``Employment``.
    """
    return {
        "level_code": "VI",
        "roles": NO_ROLES,
        "full_time_weekly_hours": WeeklyHours(Decimal(32)),
        "weekly_hours": WeeklyHours(Decimal(hours or 32)),
    }


def test_the_days_of_art_65_of_who_works_from_january() -> None:
    """8 twelfths of four days, paid in August and not in July."""
    runs = school_year()

    assert item(runs["08-regular"], "leave_giornate_permesso") == Decimal("170.21")
    assert items(runs["07-regular"], "leave_giornate_permesso") == []


def test_a_week_of_ferie_takes_six_days() -> None:
    """The month is paid whole and the balance goes down."""
    result = school(LeaveTakenEvent(date(2026, 3, 2), _FERIE, Decimal(6)))

    assert result.period_gross == Decimal("1659.55")
    assert balance(result, "ferie", 2026).residual_twelfths == 30 - 72


@pytest.mark.parametrize(("month", "paid"), [(10, "65.37"), (11, "130.73"), (12, None)])
def test_the_holidays_on_a_sunday(month: int, paid: str | None) -> None:
    """4 October, 1 November and the 4 November; 25 December is a Friday."""
    found = items(school(month=month), "sunday_holiday")

    assert found == ([] if paid is None else [Decimal(paid)])


def test_the_patron_saint_on_a_sunday() -> None:
    """7 June 2026."""
    result = school(month=6, employer={"patron_saint_day": "06-07"})

    assert item(result, "sunday_holiday") == Decimal("63.83")


@pytest.mark.parametrize(
    ("kind", "hours", "paid"),
    [
        (OvertimeKind.WEEKDAY, "5", "59.70"),
        (OvertimeKind.NIGHT, "5.6", "66.86"),
        (OvertimeKind.HOLIDAY, "7", "83.57"),
        (OvertimeKind.NIGHT_HOLIDAY, "8", "95.51"),
    ],
)
def test_the_bank_of_overtime(kind: OvertimeKind, hours: str, paid: str) -> None:
    """Four hours: nothing in March, the permits, and what is left in August."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=kind, banked=True)
    runs = school_year(events={3: (event,)})

    assert runs["03-regular"].period_gross == Decimal("1659.55")
    assert _accrued(runs["03-regular"], "banca_ore", 2026) == Decimal(hours)
    assert item(runs["08-regular"], "leave_banca_ore") == Decimal(paid)


@pytest.mark.parametrize(("hours", "most"), [(32, 150), (16, 75)])
def test_the_hours_to_study(hours: int, most: int) -> None:
    """They are paid in the month up to the limit, one more is refused."""
    study = StudyPermitKind.RIGHT_TO_STUDY
    result = school(StudyPermitEvent(_DAY, study, Decimal(most)), hours=hours)

    assert result.period_gross == school(hours=hours).period_gross
    with pytest.raises(InvalidInputError, match="right_to_study"):
        school(StudyPermitEvent(_DAY, study, Decimal(most + 1)), hours=hours)
