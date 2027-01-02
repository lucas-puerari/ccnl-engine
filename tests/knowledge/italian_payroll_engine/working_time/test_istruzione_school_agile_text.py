"""Payroll checks for the formally agile work dates of the education sector."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import OvertimeEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_DAY = date(2026, 3, 10)


def _march(*events: WorkEvent) -> PeriodResult:
    """Set 10 March as formally agile for a school collaborator.

    Returns:
        The regular payroll with any compatible events priced.
    """
    return commercio_run(
        *events,
        ccnl_id="istruzione-ricerca-aran",
        level_code="COLLABORATORE_SCOLASTICO",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        facts=PeriodFacts(agile_work_days=(_DAY,)),
    )


def test_agile_day_keeps_base_and_next_day_overtime_is_paid() -> None:
    """Art. 14(3) p. 25: EUR 1,603.39 regular plus EUR 15 x 1.30 on site."""
    assert gross_before_public_tfr(_march(), paid=True) == Decimal("1603.39")
    event = OvertimeEvent(date(2026, 3, 11), Decimal(1), Decimal(15), Decimal("1.30"))
    assert gross_before_public_tfr(_march(event), paid=True) == Decimal("1622.89")


@pytest.mark.parametrize(
    "event",
    [
        OvertimeEvent(_DAY, Decimal(1), Decimal(15), Decimal("1.30")),
        TravelAllowanceEvent(_DAY, 1, True, "none", daily_amount=Decimal(25)),
        HardshipWorkEvent(_DAY, Decimal(1), ("hardship",)),
        HardshipWorkEvent(_DAY, Decimal(1), ("risk",)),
    ],
    ids=["overtime", "travel", "hardship", "risk"],
)
def test_formally_agile_day_rejects_incompatible_claim(event: WorkEvent) -> None:
    """Art. 14(3) p. 25: an incompatible claim must be resolved before payment."""
    with pytest.raises(InvalidInputError, match="incompatible with agile work"):
        _march(event)


@pytest.mark.parametrize(
    ("agreement", "level"),
    [
        pytest.param(
            agreement, level, id=agreement, marks=pytest.mark.census(agreement)
        )
        for agreement, level in (
            ("afam-aran", "OPERATORE"),
            ("universita-aran", "FUNZIONARIO"),
            ("universita-tecnologi-aran", "TECNOLOGO"),
            ("enti-ricerca-aran", "VIII"),
        )
    ],
)
def test_the_common_clause_holds_in_the_other_sections(
    agreement: str, level: str
) -> None:
    """Art. 14(3) p. 25 is in the common part: no overtime on an agile day."""
    with pytest.raises(InvalidInputError, match="incompatible with agile work"):
        commercio_run(
            OvertimeEvent(_DAY, Decimal(1), Decimal(15), Decimal("1.30")),
            ccnl_id=agreement,
            level_code=level,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            facts=PeriodFacts(agile_work_days=(_DAY,)),
        )
