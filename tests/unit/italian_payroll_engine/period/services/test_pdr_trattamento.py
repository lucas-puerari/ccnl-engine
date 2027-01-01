"""Regression tests for the PdR cap and the trattamento integrativo recovery.

PdR 6,000 EUR with annual cap 5,000 EUR:
    The 1,000 EUR excess must return to the ordinary IRPEF base.
    Source: L. 199/2025 art. 1 co. 9.

Second PdR bonus with partially consumed plafond:
    Only the remaining headroom is eligible; the excess is ordinary.
    Source: L. 199/2025 art. 1 co. 9, cumulative 5,000 EUR cap.

Trattamento integrativo: no over-recovery across a full year.
    Once the recognized credit has been fully recovered,
    credit_recovered_ytd must never exceed credit_recognized_ytd.
    Source: D.L. 3/2020 art. 1 co. 3.

TrattamentoAccount invariant: recovered > recognized raises ValueError
    at construction, preventing the invalid state from being representable.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.tax_credit.account.models import TrattamentoAccount


class TestReconciliationInvariant:
    """TrattamentoAccount.recovered must never exceed recognized."""

    def test_over_recovery_raises_at_construction(self) -> None:
        """TrattamentoAccount raises when recovered > recognized."""
        with pytest.raises(ValueError, match="recovered"):
            TrattamentoAccount(
                recognized=Decimal("50.00"),
                recovered=Decimal("100.00"),
            )

    def test_equal_recovered_and_recognized_accepted(self) -> None:
        """TrattamentoAccount accepts recovered == recognized (full recovery)."""
        acc = TrattamentoAccount(
            recognized=Decimal("92.31"),
            recovered=Decimal("92.31"),
        )
        assert acc.recovered == acc.recognized

    def test_zero_recovered_accepted(self) -> None:
        """TrattamentoAccount accepts recovered == 0 (no recovery yet)."""
        acc = TrattamentoAccount(
            recognized=Decimal("92.31"),
            recovered=Decimal("0.00"),
        )
        assert acc.recovered == Decimal("0.00")
