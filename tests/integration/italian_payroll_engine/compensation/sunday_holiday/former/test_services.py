"""The former holiday of a worker paid by the hour (Edilizia ANCE art. 17).

Level 3 of the operai in 2026: 11.40 an hour, 91.20 for the 4 November, a
Wednesday.  A clause is swapped to see what each part of it decides.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.sunday_holiday.former import services
from italian_payroll_engine.compensation.sunday_holiday.rules import clause_of
from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext

_OPERAIO = "edilizia-ance 3 operaio"


def _november(**changes: object) -> PeriodResult:
    asked = {"hours": 160, "holidays": 1} | changes
    return building_payslip(_OPERAIO, 11, **asked)  # type: ignore[arg-type]


def _paid(result: PeriodResult) -> list[tuple[Decimal, Decimal, str]]:
    return [
        (i.quantity, i.amount, i.source)
        for i in result.pay_items
        if i.item_id.startswith("former_holiday")
    ]


def _codes(monkeypatch: pytest.MonkeyPatch, *codes: str) -> None:
    own = clause_of

    def clause(ctx: RunContext) -> SundayHolidayPay | None:
        found = own(ctx)
        assert found is not None
        return found.model_copy(update={"former_days_by_hour": codes})

    monkeypatch.setattr(services, "clause_of", clause)


def test_the_item_and_its_decision() -> None:
    """One item, 91.20, and a decision that says the day and the hours."""
    result = _november()
    assert _paid(result) == [(Decimal(1), Decimal("91.20"), "Festività soppressa")]
    (found,) = [
        d for d in result.decisions if d.reason_code == "former_holiday_by_the_hour"
    ]
    assert found.amount == Decimal("91.20")
    assert found.inputs == {"days": "2026-11-04", "hours": Decimal(8)}


def test_only_the_named_days_of_the_month_are_paid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The first and the last day of November, not one of October."""
    _codes(monkeypatch, "10-31", "11-01", "11-30")
    result = _november()
    assert _paid(result)[0][:2] == (Decimal(2), Decimal("182.40"))
    (decision,) = (
        d for d in result.decisions if d.reason_code == "former_holiday_by_the_hour"
    )
    assert decision.inputs["days"] == "2026-11-01,2026-11-30"
    leave = MaternityLeaveEvent(date(2026, 8, 1), date(2026, 11, 1))
    assert _paid(_november(events=(leave,)))[0][:2] == (Decimal(1), Decimal("91.20"))


def test_a_clause_without_former_days_pays_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No code, no item."""
    _codes(monkeypatch)
    assert _paid(_november()) == []


@pytest.mark.parametrize(
    ("until", "paid"), [(date(2026, 11, 4), 0), (date(2026, 11, 3), 1)]
)
def test_a_day_of_the_maternity_leave_is_not_paid(until: date, paid: int) -> None:
    """The last day of the leave is away, the day after it is not."""
    leave = MaternityLeaveEvent(date(2026, 7, 1), until)
    assert len(_paid(_november(events=(leave,)))) == paid


@pytest.mark.parametrize(
    ("hired", "ended", "paid"),
    [
        (date(2026, 11, 4), None, 1),
        (date(2026, 11, 5), None, 0),
        (date(2025, 5, 1), date(2026, 11, 4), 1),
    ],
)
def test_the_day_is_in_the_employment(
    hired: date, ended: date | None, paid: int
) -> None:
    """Hired or ended on the day, it is owed."""
    assert len(_paid(_november(hired=hired, ended=ended))) == paid
