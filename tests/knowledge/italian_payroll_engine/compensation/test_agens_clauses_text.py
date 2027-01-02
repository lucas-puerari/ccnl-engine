"""Mobilità, Area AF, renewal of 22 May 2025 (signed text, PDF pages).

Level C1 is paid 2,057.30 a month from 1 November 2025 (art. 68 punto 3,
p. 116) and 64.00 of professional pay, the lowest of the level (art. 72, p. 122);
the hourly divisor is 160.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    NoticeIndemnityEvent,
    ShiftKind,
    ShiftWorkEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")

_CCNL = "trasporto-ferroviario-agens"
_HIRED = date(2025, 1, 1)
_DAY = date(2026, 3, 10)


def _event_pay(
    level: str, event: WorkEvent, *, month: int = 3, ended: date | None = None
) -> Decimal:
    result = regular_period(
        month=month,
        employment=Employment(
            ccnl_id=_CCNL,
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                _HIRED,
                ended,
                TerminationCause.DISMISSAL if ended else None,
                just_cause=False if ended else None,
            ),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        events=(event,),
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    return item.amount


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "20.00"),
        (
            HolidayWorkEvent(_DAY, hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY),
            "37.12",
        ),
    ],
    ids=["night", "holiday"],
)
def test_eight_hours_at_night_or_on_a_holiday(
    event: NightShiftEvent | HolidayWorkEvent, paid: str
) -> None:
    """Art. 75 (p. 122): 2.50 an hour.  Art. 76 punto 4 (p. 123): 35%.

    The night allowance of eight hours is 20.00; the holiday one is 2,121.30
    / 160 x 8 x 35% = 37.12.
    """
    assert _event_pay("C1", event) == Decimal(paid)


@pytest.mark.parametrize(
    ("service", "paid"),
    [("rotating_24h", "22.00"), ("two_periods", "13.00")],
    ids=["rotating-24h", "two-periods"],
)
def test_ten_days_of_shift(service: str, paid: str) -> None:
    """Art. 81 punto 1 (pp. 131-132): 2.20 or 1.30 for each day of presence."""
    event = ShiftWorkEvent(
        _DAY, hours=Decimal(8), kind=ShiftKind.DAY, shifts=10, service=service
    )

    assert _event_pay("C1", event) == Decimal(paid)


@pytest.mark.parametrize(
    ("hours", "abroad", "paid"),
    [
        ("4", False, "0.00"),
        ("5", False, "16.00"),
        ("12", False, "16.00"),
        ("5", True, "20.80"),
        ("13", True, "45.50"),
    ],
    ids=["four-hours", "five-hours", "twelve-hours", "abroad-short", "abroad-day"],
)
def test_a_day_of_trasferta(hours: str, abroad: bool, paid: str) -> None:
    """Art. 77 (pp. 124-125): 16.00 over 4 hours, 35.00 over 12, abroad +30%."""
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        hours_away=Decimal(hours),
        abroad=abroad,
        outside_municipality=True,
        meals_lodging="none",
        tfr_base="none",
    )

    assert _event_pay("C1", event) == Decimal(paid)


@pytest.mark.parametrize(
    ("level", "indemnity"),
    [
        ("Q1", "15890.42"),
        ("A", "12198.01"),
        ("C1", "7599.55"),
        ("C2", "7485.17"),
        ("D1", "4892.88"),
        ("F1", "3922.87"),
    ],
)
def test_the_notice_not_given_on_dismissal(level: str, indemnity: str) -> None:
    """Art. 54 (p. 106): four, three or two months, with the extra months.

    Minimum of June 2026 (art. 68, p. 116), the lowest professional pay of the
    level (art. 72: 329.02, 212.52, 64.00, 55.00, 15.00) and 250.00 of function
    allowance for Q1, x 14/12 x the months of the level.  The article lists the pay of
    art. 68 punto 1.1 and 1.2 c-d; the 13th and 14th are kept by the reading
    declared in the agreement data (art. 2121 c.c.).
    """
    end = date(2026, 11, 30)

    assert _event_pay(level, NoticeIndemnityEvent(end), month=11, ended=end) == Decimal(
        indemnity
    )
