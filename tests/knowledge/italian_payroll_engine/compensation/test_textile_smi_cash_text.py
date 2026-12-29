"""Renewal pp. 2, 34: cash liability reaches every worker from signature."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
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
    """Renewal p. 34: 1853.17 x .06 = 111.19 for a clerk as before."""
    test_cash_allowance_applies_to_every_category(WorkerCategory.IMPIEGATO)


@pytest.mark.parametrize(
    ("year", "month", "category", "expected"),
    [
        (2026, 3, WorkerCategory.OPERAIO, Decimal("111.19")),
        (2026, 3, WorkerCategory.IMPIEGATO, Decimal("111.19")),
    ],
)
def test_cash_expansion_at_signature(
    year: int, month: int, category: WorkerCategory, expected: Decimal
) -> None:
    """Cash liability is paid to every category after signature.

    2022 p. 108 limits the old rule to clerks; renewal pp. 2, 34
    extends it on 11 November 2024. Level-3 ERN 1853.17 x 6% = 111.19.
    """

    def gross(roles: frozenset[str]) -> Decimal:
        worker = Employment(
            ccnl_id="tessile-smi",
            level_code="3",
            category=category,
            seniority=SeniorityFact.since(
                date(2022, 1, 31), SenioritySource.EMPLOYER_RECORDS
            ),
            roles=roles,
            tfr_fund=no_tfr_fund(year),
            tfr_treasury_fund=False,
            contract_type=Permanent(),
            pension_fund=NoPensionFund(),
            employment_period=EmploymentPeriod(date(2022, 1, 31), None),
        )
        return regular_period(employment=worker, year=year, month=month).period_gross

    assert gross(frozenset({"maneggio_denaro"})) - gross(frozenset()) == expected


def test_cash_for_operai_does_not_precede_signature() -> None:
    """Renewal pp. 2, 34 expands the 2022 p. 108 clerk rule on 11 November 2024."""
    level = next(lv for lv in load_ccnl("tessile-smi").levels if lv.code == "3")
    allowance = next(a for a in level.fixed_allowances if a.code == "CASH")
    assert not allowance.monthly.applies_on(date(2024, 11, 10))
    assert allowance.monthly.applies_on(date(2024, 11, 11))
    old = next(a for a in level.fixed_allowances if a.code == "CASH_OLD")
    assert old.eligible_categories == (WorkerCategory.IMPIEGATO,)
    assert old.monthly.applies_on(date(2024, 11, 10))
    assert not old.monthly.applies_on(date(2024, 11, 11))
    assert level.base_salary.value_at(date(2025, 1, 1)) * Decimal("0.06") == Decimal(
        "107.9070"
    )
