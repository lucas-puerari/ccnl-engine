"""Commercio Confcommercio art. 53, the permits of an apprentice (PDF p. 75).

The 32 hours of the first paragraph of art. 161 in full; the further ROL
hours at 50% from half the apprenticeship and 100% from its end: none in
the first half.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.types import LeaveBucket

_WORK = load_ccnl("commercio-confcommercio").work_rules
_RULES = None if _WORK is None else _WORK.leave_rules


@pytest.mark.census("commercio-confcommercio")
def test_the_apprentice_permits_of_art_53() -> None:
    """ROL at 0 then 50%; the ex festività without shares."""
    assert _RULES is not None
    permits = {p.bucket: p for p in _RULES.permits}

    assert permits[LeaveBucket.ROL].apprentice_shares == (Decimal(0), Decimal("0.5"))
    assert permits[LeaveBucket.EX_FESTIVITA].apprentice_shares is None
