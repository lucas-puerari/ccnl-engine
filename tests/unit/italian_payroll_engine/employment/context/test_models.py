"""Unit tests for TemporalContext domain type."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.calendar.tax_year.rules import TaxYearBasis, TaxYearPolicy
from italian_payroll_engine.employment.context.models import TemporalContext
from italian_payroll_engine.errors import InvalidInputError


class TestTemporalContextFromPeriod:
    """TemporalContext.from_period builds the correct axis references."""

    def test_the_three_axes_of_a_run(self) -> None:
        """First day of the competence month, cash tax year, the payment date given."""
        tctx = TemporalContext.from_period(2026, 6, date(2026, 6, 28))
        assert tctx.competence == date(2026, 6, 1)
        assert tctx.fiscal_year == 2026
        assert tctx.fiscal_year_basis is TaxYearBasis.CASH
        assert tctx.payment == date(2026, 6, 28)

    def test_fiscal_year_extended_cash(self) -> None:
        """December paid on 10 January stays in the competence year."""
        tctx = TemporalContext.from_period(2026, 12, date(2027, 1, 10))
        assert tctx.competence == date(2026, 12, 1)
        assert tctx.fiscal_year == 2026
        assert tctx.fiscal_year_basis is TaxYearBasis.EXTENDED_CASH

    def test_fiscal_year_follows_late_payment(self) -> None:
        """December paid in June two years later belongs to the payment year."""
        tctx = TemporalContext.from_period(2026, 12, date(2028, 6, 28))
        assert tctx.fiscal_year == 2028

    def test_explicit_policy(self) -> None:
        """An injected policy is used instead of the default."""
        tctx = TemporalContext.from_period(
            2026, 12, date(2027, 1, 13), policy=TaxYearPolicy()
        )
        assert tctx.fiscal_year == 2027

    def test_payment_before_competence_raises(self) -> None:
        """A payment before the competence period is rejected."""
        with pytest.raises(InvalidInputError):
            TemporalContext.from_period(2026, 6, date(2026, 5, 31))

    def test_january_competence_date(self) -> None:
        """January period produces competence = first of January."""
        tctx = TemporalContext.from_period(2026, 1, date(2026, 1, 31))
        assert tctx.competence == date(2026, 1, 1)

    def test_december_competence_date(self) -> None:
        """December period produces competence = first of December."""
        tctx = TemporalContext.from_period(2026, 12, date(2026, 12, 31))
        assert tctx.competence == date(2026, 12, 1)
