"""Signed coordinated text, art. 118 p. 279 and annex 2 p. 297.

The 1994 automatic amounts are not printed in either supplied signed text.
The employer must state the already-matured amount, not invent one from the
current salary table. Annex 2 does print four annual ACRI differences.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def _gross(
    *, personal: Decimal = Decimal(0), annual: Decimal = Decimal(0), month: int = 12
) -> Decimal:
    elements = (
        (IndividualElement("preserved_1994_allowance", personal),) if personal else ()
    )
    events = (BonusEvent(date(2026, 12, 15), annual),) if annual else ()
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                seniority=SeniorityFact.since(
                    date(1994, 12, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                individual_elements=elements,
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    ).period_gross


def test_the_legacy_canteen_difference_is_paid_at_the_thirteenth_date() -> None:
    """Annex 2 p. 297: eligible QD1/2 and areas receive EUR 9.92 annually.

    This is an annual payment in the thirteenth, not EUR 9.92 each month.
    """
    assert _gross(annual=Decimal("9.92")) - _gross() == Decimal("9.92")


def test_a_preserved_1994_automatic_amount_is_stated_by_the_employer() -> None:
    """Art. 118 p. 279: EUR 50 stated by employer adds EUR 50 monthly.

    This is illustrative, not a purported rate in the absent 1994 contract.
    """
    assert _gross(personal=Decimal(50)) - _gross() == Decimal(50)


@pytest.mark.parametrize("annual", ["154.10", "149.70", "61.64", "70.44"])
def test_the_four_printed_acri_annual_differences_are_paid_once(
    annual: str,
) -> None:
    """Annex 2 p. 297: eligible ACRI workers receive the listed annual amount.

    Only the employer knows prior ACRI status and which historic category
    applied; it sends the corresponding one-off at the 13th payment date.
    """
    assert _gross(annual=Decimal(annual)) - _gross() == Decimal(annual)
