"""Signed base Art. 10 cc. 9, 11, PDF p. 36, read on page image.

At level I in January 2026 the minimum is EUR 1,614.73 and the hourly
ratio uses 173. Four hours at 16% cost EUR 43.31, four past the annual
30% share at 50% cost EUR 56.00. Two on each side cost EUR 49.66.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.ccnl_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("before", "expected"),
    [("0", "43.31"), ("300", "56.00"), ("298", "49.66")],
)
def test_part_time_supplementary_annual_limit(before: str, expected: str) -> None:
    """The signed 16% and 50% rates straddle 30% of 1,000 annual hours."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        employment={"level_code": "I"},
        events=(
            OvertimeEvent(
                date(2026, 1, 8),
                Decimal(4),
                kind=OvertimeKind.SUPPLEMENTARY,
                supplementary_hours_before=Decimal(before),
                agreed_annual_hours=Decimal(1000),
            ),
        ),
    )
    assert amount(result, "_evt0") == Decimal(expected)
