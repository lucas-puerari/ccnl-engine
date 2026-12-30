"""Technologist injury and lower-duty protection: 2008 Arts. 35(5), 39(1).

Art. 2 of the 2026 sequence (PDF p. 4) gives university legal treatment,
not university accessory pay. Its March 2026 band 0-5 salary is EUR 2,878.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def _run(*events: WorkEvent, element: Decimal | None = None) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2022, 1, 1)),
        individual_elements=(
            IndividualElement("non_absorbable_protection", element, absorbable=False),
        )
        if element
        else (),
    )


def test_individual_protection() -> None:
    """2008 Art. 35(5), p. 28: non-absorbable difference is an employer fact.

    If the employer states a EUR 100 monthly personal difference, the
    amount paid is EUR 2,878.15 + EUR 100 = EUR 2,978.15; the source
    gives no lower-duty salary of a technologist to calculate that 100.
    """
    assert gross_before_public_tfr(_run()) == Decimal("2878.15")
    assert gross_before_public_tfr(_run(element=Decimal(100))) == Decimal("2978.15")


def test_workplace_injury() -> None:
    """2008 Art. 39(1), p. 30: 19 injury days retain EUR 2,878.15.

    Fundamental pay is the sequence tabular alone. There is no separate
    INAIL advance or university area allowance to add a second time.
    """
    ordinary = _run()
    injured = _run(WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 20)))
    assert gross_before_public_tfr(ordinary) == Decimal("2878.15")
    assert gross_before_public_tfr(
        injured
    ) - injured.unpaid_absence_deduction == gross_before_public_tfr(ordinary)
