"""Tests for fixed-term leave limits."""

from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal, localcontext

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.leave.term.models import TermLeaveBank, TermLeaveDates
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)


@pytest.mark.parametrize("day", [date(2026, 1, 1), date(2026, 12, 31)])
def test_term_endpoints_are_inclusive(day: date) -> None:
    """Both endpoints qualify for the full year's annual entitlement."""
    bank = TermLeaveBank(minimum_months=6, provenance=_SOURCE)
    dates = TermLeaveDates(date(2026, 1, 1), FixedTerm(term_ends_on=date(2026, 12, 31)))
    assert bank.limit(Decimal(365), dates, day) == Decimal(365)


def test_half_unit_rounds_up_independently_of_decimal_context() -> None:
    """A full year at 182.5 units rounds to 183, not half-even 182."""
    bank = TermLeaveBank(minimum_months=6, round_half_up_only=True, provenance=_SOURCE)
    dates = TermLeaveDates(date(2026, 1, 1), FixedTerm(term_ends_on=date(2026, 12, 31)))
    with localcontext() as context:
        context.rounding = ROUND_HALF_EVEN
        assert bank.limit(Decimal("182.5"), dates, date(2026, 3, 1)) == Decimal(183)


def test_missing_dates_identify_leave_feature() -> None:
    """An undated term reports the feature needing the missing fact."""
    bank = TermLeaveBank(minimum_months=6, provenance=_SOURCE)
    with pytest.raises(MissingRequiredFactError) as exc:
        bank.limit(Decimal(18), TermLeaveDates(None, FixedTerm()), date(2026, 3, 1))
    assert exc.value.feature == "leave"
    assert str(exc.value) == (
        "Fixed-term leave needs hire date and agreed expiry or planned months"
    )
