"""Classification of the deferred supplementary average notice."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.employment.fact.supplementary.rules import (
    supplementary_average_issue,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    WEEKDAY,
    context,
)


def test_unstated_deferred_supplementary_average_does_not_block_base_salary() -> None:
    """An unknown deferred average is a notice, not a blocker of current wages."""
    hour = OvertimeEvent(
        WEEKDAY,
        Decimal(1),
        kind=OvertimeKind.SUPPLEMENTARY,
        multiplier=Decimal("1.00"),
    )
    ctx = context("vigilanza-privata-assiv", "4", hour, category=WorkerCategory.OPERAIO)

    issue = supplementary_average_issue(ctx)

    assert issue is not None
    assert issue.capability == "base_salary"
    assert issue.blocks is False
