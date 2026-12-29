"""Exercise elective former-festivity branches without changing other agreements."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import HolidayWorkEvent
from tests.knowledge.italian_payroll_engine.compensation.test_agri_staff_open_text import (  # noqa: E501
    _month,
)
from tests.knowledge.italian_payroll_engine.portieri_cases import (
    month as portieri_month,
)


def _further(day: date | None) -> Decimal:
    events = (
        () if day is None else (HolidayWorkEvent(day, supplement_amount=Decimal(0)),)
    )
    result = _month(events=events)
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("further_holiday")),
        Decimal(0),
    )


def test_former_days_require_the_election_only_where_agreed() -> None:
    """No event, other date, and elected day; old automatic contracts unchanged."""
    assert _further(None) == 0
    assert _further(date(2026, 3, 20)) == 0
    assert _further(date(2026, 3, 19)) == Decimal("46.82")
    assert any(
        issue.code == "former_festivity_paid"
        for issue in portieri_month("A3", 3).issues
    )
