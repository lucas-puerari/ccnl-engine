"""Runs of a year set aside when the base salary of the level is not in force.

ANAS is the bundled case: its pay tables (CCNL 2025-2027, "Tabella
retributiva") start with the tranche of 1 March 2026.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.inputs import Employment, Permanent
from ccnl_engine.errors import UnknownLevelError
from ccnl_engine.period.repositories import (
    BundledKnowledgeRepository,
)
from ccnl_engine.period.services import bundled_policies
from ccnl_engine.year.competence.inputs import CompetenceYearPlan
from ccnl_engine.year.payment.services import prepare_year
from ccnl_engine.year.tax_year.inputs import TaxYearPlan
from ccnl_engine.year.tax_year.services import calculate_tax_year

_REPO = BundledKnowledgeRepository()
_EMPLOYER = EmployerProfile(headcount=Headcount(50))


def _plan(level_code: str = "A1") -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="lavanderie-industriali-assosistema",
            level_code=level_code,
            contract_type=Permanent(),
        ),
        employer=_EMPLOYER,
    )


def test_the_runs_before_the_tables_are_set_aside() -> None:
    """January to April have no base salary; May onwards are kept."""
    prepared = prepare_year(_plan(), _REPO)

    assert [u.payment.competence.month for u in prepared.uncovered] == [1, 2, 3, 4]
    assert min(p.payment.competence for p in prepared.payments) == date(2026, 5, 1)


def test_an_unknown_level_is_rejected_before_any_run() -> None:
    """The level whose base salary is read must exist."""
    with pytest.raises(UnknownLevelError):
        prepare_year(_plan("Z9"), _REPO)


def test_a_tax_year_lists_the_runs_it_left_out() -> None:
    """The tax year degrades like the competence year: partial, not payable."""
    result = calculate_tax_year(
        TaxYearPlan(tax_year=2026, competence_years=(_plan(),)),
        repo=_REPO,
        resolver=bundled_policies(),
    )

    left_out = [str(u.payment.run_id) for u in result.uncovered_runs]
    assert left_out == [f"2026-0{m}-regular" for m in range(1, 5)]
    assert all(p.run_id.month >= 5 for p in result.payments)
    assert result.conguaglio is not None
    assert not result.is_payable
