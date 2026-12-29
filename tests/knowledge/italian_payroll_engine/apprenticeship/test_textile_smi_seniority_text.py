"""SMI art. 31 B, signed 2022 PDF p. 47: apprenticeship counts as seniority.

A professional apprentice destined for level 3 reaches the second period
(level 2) after twelve months. At 24 months the first biennial step is
EUR 7.23, the amount attached to the current level 2 (art. 46 p. 67).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    Apprentice,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_apprenticeship_counts_towards_the_first_biennial_step() -> None:
    """The level 2 apprentice receives its EUR 7.23 step at month 24."""
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact(
            months=24,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
            apprenticeship_months=24,
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Apprentice(months_elapsed=24, track="prof_L3"),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment, year=2026, month=3)
    assert [
        item.amount for item in result.pay_items if "seniority" in item.item_id
    ] == [Decimal("7.23")]
