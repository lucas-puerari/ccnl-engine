"""Commercio Confcommercio arts. 58 and 109, Fon.Te. in the 2026 text.

Art. 109 (PDF p. 106): the employer pays 1.55% of the pay that counts for
the TFR, the worker at least 0.55%, the 22 EUR of the quota associativa
within them.  Art. 58 (PDF p. 77): for an apprentice the employer pays
1.05% of the same base, the quota included.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_FUNDS = load_ccnl("commercio-confcommercio").parameters.employer_funds
_FONTE = next(f for f in _FUNDS if f.code == "FONTE")
_DAY = date(2026, 6, 1)


@pytest.mark.census("commercio-confcommercio")
def test_the_rates_of_art_109() -> None:
    """1.55% employer, 0.55% worker minimum, on the TFR base."""
    assert _FONTE.rate.value_at(_DAY) == Decimal("0.0155")
    assert _FONTE.employee_min_rate is not None
    assert _FONTE.employee_min_rate.value_at(_DAY) == Decimal("0.0055")
    assert _FONTE.contribution_base == "tfr_base"


@pytest.mark.census("commercio-confcommercio")
def test_the_apprentice_rate_of_art_58() -> None:
    """1.05% employer for the whole apprenticeship."""
    assert _FONTE.apprentice_rate is not None
    assert _FONTE.apprentice_rate.value_at(_DAY) == Decimal("0.0105")
