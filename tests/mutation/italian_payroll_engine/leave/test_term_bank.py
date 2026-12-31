"""Direct eligibility, overlap and rounding tests for a fixed-term leave bank."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.leave.term.models import TermLeaveBank, TermLeaveDates
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.medical.handlers import visit_bank
from italian_payroll_engine.types import present

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_JANUARY = date(2026, 1, 1)
_MARCH = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("hire", "contract"),
    [(None, FixedTerm(planned_months=6)), (_JANUARY, FixedTerm())],
)
def test_a_bank_without_agreed_dates_cannot_be_prorated(
    hire: date | None, contract: FixedTerm
) -> None:
    """Missing dates are requested rather than assuming a full-year bank."""
    bank = TermLeaveBank(minimum_months=6, provenance=_SOURCE)
    with pytest.raises(MissingRequiredFactError, match="agreed expiry"):
        bank.limit(Decimal(18), TermLeaveDates(hire, contract), _MARCH)


@pytest.mark.parametrize(
    ("end", "day"),
    [
        (date(2026, 6, 29), _MARCH),
        (date(2026, 6, 30), date(2025, 12, 31)),
        (date(2026, 6, 30), date(2026, 7, 1)),
    ],
)
def test_ineligible_dates_grant_zero(end: date, day: date) -> None:
    """A short term and dates on either side of an eligible term grant zero."""
    bank = TermLeaveBank(minimum_months=6, provenance=_SOURCE)
    dates = TermLeaveDates(_JANUARY, FixedTerm(term_ends_on=end))
    assert bank.limit(Decimal(18), dates, day) == 0


@pytest.mark.parametrize("rounded", [False, True])
def test_term_split_at_the_year_boundary_and_fallback_to_planned_months(
    rounded: bool,
) -> None:
    """Six months from Oct. 1 span 90 days of 2026; 18 x 90/365 is 4.4384."""
    bank = TermLeaveBank(
        minimum_months=6, round_half_up_only=rounded, provenance=_SOURCE
    )
    dates = TermLeaveDates(date(2025, 10, 1), FixedTerm(planned_months=6))
    assert round(bank.limit(Decimal(18), dates, _MARCH), 4) == Decimal("4.4384")


def test_fraction_at_least_half_rounds_up_only_when_configured() -> None:
    """213 inclusive days grant 10.5041 hours, or 11 under the rounding option."""
    bank = TermLeaveBank(minimum_months=6, provenance=_SOURCE)
    dates = TermLeaveDates(_JANUARY, FixedTerm(term_ends_on=date(2026, 8, 1)))
    assert round(bank.limit(Decimal(18), dates, _MARCH), 4) == Decimal("10.5041")
    rounded = bank.model_copy(update={"round_half_up_only": True})
    assert rounded.limit(Decimal(18), dates, _MARCH) == 11


@pytest.mark.parametrize(
    ("configured", "fixed", "expected", "path"),
    [
        (False, True, "9", "medical_visit_hours_limit"),
        (True, False, "9", "medical_visit_hours_limit"),
        (True, True, "5.2521", "medical_visit_fixed_term_bank"),
    ],
)
def test_visit_clause_prorates_the_part_time_bank_only_for_configured_terms(
    configured: bool, fixed: bool, expected: str, path: str
) -> None:
    """Half-time reduces 18 to 9 before any calendar-year term proration."""
    work = present(load_ccnl("sanita-aran").work_rules)
    clause = present(work.sickness_rules)
    if not configured:
        clause = clause.model_copy(update={"medical_visit_fixed_term_bank": None})
    dates = TermLeaveDates(_JANUARY, FixedTerm(term_ends_on=date(2026, 8, 1)))
    limit, rule, source = visit_bank(
        clause, Decimal("0.5"), dates if fixed else None, _MARCH
    )
    assert round(limit, 4) == Decimal(expected)
    assert rule.endswith(path)
    assert source.page == ("75" if configured and fixed else "79")
