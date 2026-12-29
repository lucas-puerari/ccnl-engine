"""Overtime and premiums in the TFR base of a domestic worker.

Art. 41 c. 1 of the CCNL lavoro domestico (28 October 2025, PDF p. 47) counts
the TFR "sull'ammontare delle retribuzioni percepite nell'anno": the whole pay
received, over 13.5, whether the work is regular or not.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_DAY = date(2026, 3, 8)
_OVERTIME = OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.HOLIDAY)
_NIGHTS = NightShiftEvent(_DAY, hours=Decimal(20))


def _tfr(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if i.kind == "tfr_accrual_item")
    return item.amount


@pytest.mark.census(
    "lavoro-domestico-convivente",
    "lavoro-domestico-convivente-orario-ridotto",
    "lavoro-domestico-non-convivente",
)
@pytest.mark.parametrize("event", [_OVERTIME, _NIGHTS], ids=["overtime", "nights"])
@pytest.mark.parametrize(
    ("ccnl_id", "month", "paid", "accrued"),
    [
        pytest.param(
            "lavoro-domestico-convivente",
            "92.83",
            {_OVERTIME: "85.69", _NIGHTS: "21.42"},
            {_OVERTIME: "99.18", _NIGHTS: "94.42"},
            id="lavoro-domestico-convivente",
        ),
        pytest.param(
            "lavoro-domestico-convivente-orario-ridotto",
            "69.42",
            {_OVERTIME: "115.35", _NIGHTS: "28.84"},
            {_OVERTIME: "77.97", _NIGHTS: "71.56"},
            id="lavoro-domestico-convivente-orario-ridotto",
        ),
        pytest.param(
            "lavoro-domestico-non-convivente",
            "95.65",
            {_OVERTIME: "119.20", _NIGHTS: "29.80"},
            {_OVERTIME: "104.48", _NIGHTS: "97.86"},
            id="lavoro-domestico-non-convivente",
        ),
    ],
)
def test_overtime_and_premiums_are_in_the_tfr(
    ccnl_id: str,
    month: str,
    paid: dict[OvertimeEvent | NightShiftEvent, str],
    accrued: dict[OvertimeEvent | NightShiftEvent, str],
    event: OvertimeEvent | NightShiftEvent,
) -> None:
    """Ten hours of Sunday overtime at 160%, or twenty night hours at 20%.

    Level BS.  Live-in: 1253.19 / 234 x 16 = 85.69 and x 4 = 21.42; the TFR of
    1253.19 / 13.5 = 92.83 becomes 1338.88 / 13.5 = 99.18 and 1274.61 / 13.5 =
    94.42.  Art. 14 c. 2: 937.19 / 130 gives 115.35 and 28.84.  Non convivente:
    1291.33 / 173.33 gives 119.20 and 29.80.  No event says it is regular.
    """
    plain = domestic_month(ccnl_id, "BS", 3)
    worked = domestic_month(ccnl_id, "BS", 3, event)

    assert _tfr(plain) == Decimal(month)
    assert worked.period_gross - plain.period_gross == Decimal(paid[event])
    assert _tfr(worked) == Decimal(accrued[event])
    assert not [i for i in worked.issues if i.code.startswith("supplement_")]
