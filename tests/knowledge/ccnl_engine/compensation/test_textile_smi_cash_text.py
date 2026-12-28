"""SMI art. 110, signed 2022 PDF p. 108: cash liability pays 6% of ERN.

Level 3 in March 2026 has ERN EUR 1,853.17; 6% is EUR 111.19.
The allowance is only for a clerk normally handling cash with error liability.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_cash_handling_is_six_percent_of_ern() -> None:
    """The role alone adds EUR 111.19, not 6% of ERN plus other allowances."""
    def run(roles: frozenset[str]) -> Decimal:
        worker = Employment(
            ccnl_id="tessile-smi",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            seniority=SeniorityFact.since(
                date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            roles=roles,
            tfr_fund=no_tfr_fund(2026),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
            employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        )
        return regular_period(employment=worker, year=2026, month=3).period_gross

    assert run(frozenset({"maneggio_denaro"})) - run(frozenset()) == Decimal(
        "111.19"
    )
