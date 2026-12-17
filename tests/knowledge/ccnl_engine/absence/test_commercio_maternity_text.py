"""Commercio Confcommercio art. 201, maternity in the 2026 text (PDF p. 215).

During the congedo di maternità of the first and second paragraph (the
months before and after the birth, five in all) the employer tops the INPS
indemnity of 80% up to 100% of the net monthly pay.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("commercio-confcommercio").work_rules
_ABSENCE = None if _WORK is None else _WORK.insured_absence


@pytest.mark.census("commercio-confcommercio")
def test_the_maternity_top_up_of_art_201() -> None:
    """100% of the net pay for the 150 days of the compulsory leave."""
    assert _ABSENCE is not None
    maternity = _ABSENCE.maternity

    assert maternity is not None
    assert maternity.integration_rate == Decimal(1)
    assert maternity.net_basis is True
    assert maternity.integration_days == 150
