"""Signing window validation for tax regimes."""

from datetime import date

import pytest

from italian_payroll_engine.regime.models import _check_signing_order


def test_reversed_signing_window_identifies_both_dates() -> None:
    """The error identifies the reversed endpoints of the signing window."""
    with pytest.raises(ValueError, match="agreements_signed_from") as exc_info:
        _check_signing_order(date(2026, 2, 1), date(2026, 1, 1))

    assert str(exc_info.value) == (
        "agreements_signed_from 2026-02-01 is after agreements_signed_until 2026-01-01"
    )
