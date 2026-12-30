"""The board and lodging of a domestic worker in a month of unpaid absences.

Level BS live-in: 1,053.39 of cash and 199.80 of board and lodging in kind,
both in the TFR base (art. 41 c. 1), the second not due on an unpaid day (art.
19 c. 6).  Level BS not live-in: 1,291.33 of cash, nothing in kind.  July 2026
has 27 Mondays to Saturdays, one more than the divisor.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

_D = Decimal
_LIVE_IN = "lavoro-domestico-convivente"
_NOT_LIVE_IN = "lavoro-domestico-non-convivente"


def _off(
    first: int, last: int, days: int | None, rate: str | None = None
) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 7, first),
        _D(8 * (days or 27)),
        end_date=date(2026, 7, last),
        working_days=days,
        suspends_accrual=False,
        no_pay_due=True,
        hourly_rate=None if rate is None else _D(rate),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "events", "paid_hours", "deducted", "tfr"),
    [
        (_LIVE_IN, (_off(1, 31, 27),), 0, "1053.39", "0.00"),
        (_LIVE_IN, (_off(1, 31, None),), 0, "1053.39", "0.00"),
        (_LIVE_IN, (_off(1, 10, 9), _off(11, 31, 18)), 0, "1053.39", "0.00"),
        (_LIVE_IN, (_off(1, 30, 26),), 8, "1012.88", "3.57"),
        (_LIVE_IN, (_off(1, 29, 25),), 16, "972.36", "7.14"),
        (_LIVE_IN, (_off(1, 31, 27, "4.00"),), 0, "864.00", "14.03"),
        (_NOT_LIVE_IN, (_off(1, 31, 27),), 0, "1291.33", "0.00"),
        (_NOT_LIVE_IN, (_off(1, 31, None),), 0, "1291.33", "0.00"),
        (_NOT_LIVE_IN, (_off(1, 30, 26),), 8, "1241.66", "3.68"),
    ],
)
def test_the_value_in_kind_follows_the_cash(
    ccnl_id: str,
    events: tuple[AbsenceEvent, ...],
    paid_hours: int,
    deducted: str,
    tfr: str,
) -> None:
    """A whole month leaves no TFR, not 27/26 of the board off it.

    26 days of 27 leave one day of cash, 1,053.39 / 26 = 40.52 (40.51 after
    the cent of the deduction); the board loses the same share, 199.80 x
    1,012.88 / 1,053.39 = 192.12: (1,253.19 - 1,012.88 - 192.12) / 13.5 =
    3.57.  25 days: 199.80 x 972.36 / 1,053.39 = 184.43, (1,253.19 - 972.36 -
    184.43) / 13.5 = 7.14.  At the rate of the caller, 216 hours at 4.00, the
    27 days take off the value of the month and no more: (1,253.19 - 864.00 -
    199.80) / 13.5 = 14.03.  Not live-in: (1,291.33 - 1,241.66) / 13.5 = 3.68.
    """
    result = domestic_month(
        ccnl_id,
        "BS",
        7,
        *events,
        period=EmploymentPeriod(date(2025, 1, 1)),
        paid_hours=_D(paid_hours),
    )
    amounts: dict[str, Decimal] = {i.kind: i.amount for i in result.pay_items}

    assert result.unpaid_absence_deduction == _D(deducted)
    assert amounts["tfr_accrual_item"] == _D(tfr)
