"""Signed ABI art. 107(5), coordinated PDF p. 254: preserve higher prior pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_a_promotion_preserves_the_previously_earned_personal_amount() -> None:
    """3A1 EUR 2,742.34 + 660 = 3,402.34; 3A4 EUR 3,341.90 + 60.44.

    Art. 107(5): the employer states the already-matured personal balance
    after absorbing EUR 599.56 of its old EUR 660 against the higher table.
    """
    hired = EmploymentPeriod(date(2026, 1, 1))
    before = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=hired,
        individual_elements=(IndividualElement("old_personal", Decimal(660)),),
    )
    after = commercio_run(
        month=4,
        ccnl_id="bancari-abi",
        level_code="3A4",
        employment_period=hired,
        individual_elements=(
            IndividualElement(
                "promotion_personal",
                Decimal("60.44"),
                steps_only=True,
                as_of=date(2026, 4, 1),
            ),
        ),
    )
    assert before.period_gross == Decimal("3402.34")
    assert after.period_gross == Decimal("3402.34")


def test_personal_balance_survives_renewal_but_new_step_absorbs_full_amount() -> None:
    """3306.90 + 60.44; then 3341.90 + 60.44 until the April step.

    April pays 41.55 + 7.99 = 49.54, reducing the balance to 10.90.
    """
    element = IndividualElement(
        "promotion_personal", Decimal("60.44"), as_of=date(2026, 2, 1), steps_only=True
    )
    feb, mar, apr = (
        commercio_run(
            ccnl_id="bancari-abi",
            level_code="3A4",
            month=month,
            seniority=SeniorityFact(48, date(2026, 4, 1), SenioritySource.PAYSLIP),
            individual_elements=(element,),
        ).period_gross
        for month in (2, 3, 4)
    )
    assert feb == Decimal("3367.34")
    assert mar == apr == Decimal("3402.34")
