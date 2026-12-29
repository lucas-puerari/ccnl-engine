"""Renewal p. 34: cash liability pays every worker 6% of ERN from 2025."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize("category", list(WorkerCategory), ids=lambda c: c.value)
def test_cash_allowance_applies_to_every_category(category: WorkerCategory) -> None:
    """a1: 1853.17 x .06 = 111.19 for each category, not just clerks."""

    def run(roles: frozenset[str]) -> Decimal:
        worker = Employment(
            ccnl_id="tessile-smi",
            level_code="3",
            category=category,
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

    assert run(frozenset({"maneggio_denaro"})) - run(frozenset()) == Decimal("111.19")


def test_cash_handling_is_six_percent_of_ern() -> None:
    """a1: renewal p. 34: 1853.17 x .06 = 111.19 for a clerk as before."""
    test_cash_allowance_applies_to_every_category(WorkerCategory.IMPIEGATO)
