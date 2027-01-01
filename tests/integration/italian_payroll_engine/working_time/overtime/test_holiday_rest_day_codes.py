"""Bancari ABI overtime on a holiday or the rest day, and Impianti sportivi night.

Art. 114 c. 15 prints no daytime overtime rate for those days; art. 115
pays the work on them at the art. 114 hourly pay plus 30% (weekday holiday)
or 25% (rest day).  The bands carry the OT_ prefix the engine reads, so two
hours of level 3A1 in March 2026 are priced like the two weekday hours
(25%: 33.46, an hour of 13.382) at their own rate: 2 x 13.382 x 1.30 =
34.79 and 33.46.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.integration.italian_payroll_engine.working_time.overtime.test_policies import (  # noqa: E501
    _run,
)


@pytest.mark.parametrize(
    ("kind", "amount", "band"),
    [
        (OvertimeKind.WEEKDAY, "33.46", "OT_DIURNO"),
        (OvertimeKind.HOLIDAY, "34.79", "OT_FESTIVO"),
        (OvertimeKind.REST_DAY, "33.46", "OT_RIPOSO"),
    ],
)
def test_bancari_holiday_and_rest_day_overtime(
    kind: OvertimeKind, amount: str, band: str
) -> None:
    """Each day kind is priced at its band, no longer rejected."""
    result = _run(
        OvertimeEvent(date(2026, 3, 12), Decimal(2), kind=kind), "bancari-abi", "3A1"
    )
    priced = [
        (d.amount, d.inputs.get("band_code"))
        for d in result.decisions
        if d.capability == "overtime" and d.inputs.get("band_code")
    ]
    assert priced == [(Decimal(amount), band)]
