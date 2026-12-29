"""SMI art. 12 F signed 2022 PDF p. 17; renewal PDF p. 4.

The full-year guarantee is EUR 300 in January 2025 and EUR 350 in
January 2026. A half-time worker earns EUR 175 in January 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(year: int) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact.since(
            date(2023, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(year),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(date(2023, 1, 1), None),
    )


@pytest.mark.parametrize(("above", "expected"), [("0", "350.00"), ("150", "200.00")])
def test_january_guarantee_has_the_signed_amount(above: str, expected: str) -> None:
    """The renewal pays EUR 350 less prior-year additional compensation."""
    result = regular_period(
        employment=_worker(2026),
        year=2026,
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=False),
        prior_year=PriorYearTaxFacts(pay_above_ccnl=Decimal(above)),
    )
    assert [i.amount for i in result.pay_items if i.kind == "bonus_earning"] == [
        Decimal(expected)
    ]
