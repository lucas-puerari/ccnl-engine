"""An unpaid absence of a domestic worker with board and lodging in kind.

CCNL lavoro domestico of 28 October 2025.  Art. 19 c. 6: "In caso di permesso
non retribuito, non è dovuta l'indennità sostitutiva del vitto e
dell'alloggio".  The day off is 1/26 of the cash pay (chiarimento a verbale
1), and 199.80 / 26 of board and lodging leave the TFR base with it (art. 41
c. 1 counts their value among the pay received).  Level BS in March 2026:
1053.39 live-in, 737.39 live-in of art. 14 c. 2, 1291.33 non convivente.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    LeaveHours,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"


def _paid(
    ccnl_id: str, level: str, days: int | None, rate: Decimal | None = None
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the deduction, the TFR quota and the net of March.

    Returns:
        The three amounts of the run with an absence of ``days`` from 2 March.
    """
    hours = Decimal(8 * (days or 1))
    last = date(2026, 3, 31 if days == 26 else 1 + (days or 1))
    event = AbsenceEvent(
        date(2026, 3, 1 if days == 26 else 2),
        hours,
        rate,
        end_date=last,
        suspends_accrual=False,
        no_pay_due=days is not None,
        working_days=days,
    )
    result = domestic_month(
        ccnl_id,
        level,
        3,
        event,
        period=EmploymentPeriod(date(2025, 1, 1)),
        roles=frozenset(),
        paid_hours=Decimal(0),
    )
    amounts = {i.kind: i.amount for i in result.pay_items}
    return (
        amounts["absence_deduction"],
        amounts["tfr_accrual_item"],
        result.period_net,
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "days", "deduction", "tfr", "net"),
    [
        (_LIVE_IN, "BS", 1, "40.52", "89.26", "1012.87"),
        (_LIVE_IN, "BS", 26, "1053.39", "0.00", "0.00"),
        (_REDUCED, "BS", 1, "28.36", "66.75", "709.03"),
        (_REDUCED, "BS", 26, "737.39", "0.00", "0.00"),
        (_HOURLY, "BS_NOTTE", 1, "46.59", "100.51", "1164.79"),
        (_HOURLY, "BS_NOTTE", 26, "1211.38", "0.00", "0.00"),
    ],
)
def test_the_days_off_leave_the_cash_and_the_board(
    ccnl_id: str, level: str, days: int, deduction: str, tfr: str, net: str
) -> None:
    """One day: 1053.39 / 26 = 40.52 off the cash pay and 7.68 off the base.

    TFR (1253.19 - 40.52 - 7.68) / 13.5 = 89.26; a month off owes nothing.
    The value in kind was never cash: 1253.19 / 26 = 48.20 is not the day.
    """
    paid = _paid(ccnl_id, level, days)

    assert paid == (Decimal(deduction), Decimal(tfr), Decimal(net))


@pytest.mark.parametrize(
    ("ccnl_id", "days", "tfr", "net"),
    [
        (_LIVE_IN, 1, "89.30", "1013.39"),
        (_LIVE_IN, None, "89.87", "1013.39"),
        (_HOURLY, 1, "92.69", "1251.33"),
    ],
)
def test_a_stated_rate_takes_the_board_of_whole_days(
    ccnl_id: str, days: int | None, tfr: str, net: str
) -> None:
    """8 hours at 5 euro: (1253.19 - 40 - 7.68) / 13.5 = 89.30.

    Hours alone leave the board of the day, 89.87; a worker paid by the hour
    has none, (1291.33 - 40) / 13.5 = 92.69.
    """
    paid = _paid(ccnl_id, "BS", days, Decimal(5))

    assert paid == (Decimal("40.00"), Decimal(tfr), Decimal(net))


@pytest.mark.parametrize(
    ("ccnl_id", "deduction", "tfr"),
    [
        (_LIVE_IN, "18.01", "92.83"),
        (_REDUCED, "22.69", "69.42"),
        (_HOURLY, "29.80", "95.65"),
    ],
)
def test_hours_inps_pays_are_hours_of_cash_pay(
    ccnl_id: str, deduction: str, tfr: str
) -> None:
    """Art. 21 c. 4: 4 hours of the leave, 1053.39 / 234 x 4 = 18.01.

    INPS pays them and they mature the TFR whole, board and lodging included.
    In the reduced week the hour is 737.39 / 130, in the other 1291.33 /
    173.33.
    """
    event = GenderViolenceLeaveEvent(hours=(LeaveHours(date(2026, 3, 9), Decimal(4)),))
    result = domestic_month(
        ccnl_id, "BS", 3, event, period=EmploymentPeriod(date(2025, 1, 1))
    )
    amounts = {i.kind: i.amount for i in result.pay_items}

    assert amounts["absence_deduction"] == Decimal(deduction)
    assert amounts["tfr_accrual_item"] == Decimal(tfr)
