"""2013 GPG art. 102, PDF p. 70: fine and unpaid disciplinary suspension."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent, DisciplinaryFineEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _run(*events: AbsenceEvent | DisciplinaryFineEvent) -> PeriodResult:
    return commercio_run(
        *events,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


@pytest.mark.parametrize(
    ("asked", "due", "above"),
    [("20.00", "20.00", False), ("33.96", "33.96", False), ("50.00", "33.96", True)],
    ids=["within", "at-cap", "over-cap"],
)
def test_four_hours_cap_the_fine(asked: str, due: str, above: bool) -> None:
    """Four times 1,468.88 / 173 = EUR 33.96, deducted after gross pay."""
    result = _run(DisciplinaryFineEvent(date(2026, 4, 8), Decimal(asked)))
    assert result.period_gross == Decimal("1468.88")
    assert amounts(result, "disciplinary_fine") == [Decimal(due)]
    assert ("disciplinary_fine_above_cap" in {i.code for i in result.issues}) is above


def test_six_days_are_the_maximum_disciplinary_suspension() -> None:
    """Six daily shares: 6 x (1,468.88 / 26) = EUR 338.97, round at end."""
    result = _run(
        AbsenceEvent(
            date(2026, 4, 8),
            Decimal(48),
            end_date=date(2026, 4, 13),
            working_days=6,
            suspends_accrual=False,
            no_pay_due=True,
            reason="disciplinary_suspension",
        )
    )
    assert result.unpaid_absence_deduction == Decimal("338.97")
