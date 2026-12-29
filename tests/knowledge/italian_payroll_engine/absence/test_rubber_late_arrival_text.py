"""Art. 47, signed base PDF p. 80: a delay up to 30 minutes loses 30 minutes."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("minutes", "unpaid_hours"), [(1, "0.5"), (30, "0.5"), (45, "0.75")]
)
def test_late_arrival(minutes: int, unpaid_hours: str) -> None:
    """The caller rounds delays of 1-30 minutes to half an hour.

    At level I the January 2026 minimum is EUR 1,614.73. January has 22
    weekdays (176 hours). Half an hour costs 1,614.73 / 176 / 2 = 4.59;
    45 minutes cost 1,614.73 / 176 * 0.75 = 6.88 (cent rounding).
    """
    assert minutes > 0
    event = AbsenceEvent(date(2026, 1, 5), Decimal(unpaid_hours), no_pay_due=True)
    result = regular_period(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="I",
        year=2026,
        month=1,
        events=(event,),
    )
    (decision,) = (d for d in result.decisions if d.capability == "absence")
    assert decision.amount == Decimal("-4.59" if minutes <= 30 else "-6.88")
