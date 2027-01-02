"""Art. 31 p. 42: premium on the holiday; settle only the unrested hours."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import HolidayWorkEvent, OvertimeEvent
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"


def test_expired_rest_only_pays_the_hours_not_the_premium() -> None:
    """Easter Monday turn €17.82. Four of eight hours left: 1506.44 / 156 x 4."""
    holiday = date(2026, 4, 6)
    turn = HolidayWorkEvent(
        holiday,
        hours=Decimal(8),
        shifts=1,
        service="over_half_shift",
    )
    worked = commercio_run(turn, month=4, ccnl_id=_CCNL, level_code="A1")
    overtime = OvertimeEvent(
        holiday, Decimal(4), kind=OvertimeKind.HOLIDAY, banked=True
    )
    premium_only = commercio_run(overtime, month=4, ccnl_id=_CCNL, level_code="A1")
    before = commercio_run(month=7, ccnl_id=_CCNL, level_code="A1")
    settlement = HolidayWorkEvent(date(2026, 8, 6), unrested_hours=Decimal(4))
    after = commercio_run(settlement, month=8, ccnl_id=_CCNL, level_code="A1")
    assert worked.period_gross == Decimal("1524.26")
    assert not any(i.code == "supplement_hours_not_posted" for i in worked.issues)
    assert premium_only.period_gross == Decimal("1518.03")  # base + 30% x 4 hours
    assert before.period_gross == Decimal("1506.44")
    assert after.period_gross == Decimal("1545.07")
    assert [d.amount for d in after.decisions if d.capability == "holiday_work"] == [
        Decimal("38.63")
    ]
