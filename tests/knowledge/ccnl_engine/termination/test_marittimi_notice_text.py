"""Marittimi, personale di terra: the notice in the TFR (section 15, PDF p. 27).

Page image: art. 32 c. 7 counts the notice, "anche se sostituito dalla
corrispondente indennità", in the service "agli effetti del trattamento di
fine rapporto"; art. 33 c. 2 lists the pay useful for the TFR, the same items
the indemnity is made of by art. 32 c. 5.  The worker-favourable reading of
the two puts the indemnity in the base.

By hand, level IV hired on 1 June 2025, act of 10 March 2026: 2313.255 a
month, 1 month and a half from the 16th, 3469.88; / 13.5 = 257.03 less 0.50%,
17.35: 239.67 between two rounded quotas.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from tests.knowledge.ccnl_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)


def test_the_indemnity_is_in_the_tfr_base() -> None:
    """Against the same worker dismissed for just cause."""
    leaver = Leaver("marittimi-industria-armatoriale", "IV", date(2025, 6, 1))
    paid = terminate(leaver, date(2026, 3, 10))
    just = terminate(leaver, date(2026, 3, 10), just_cause=True)

    assert decision(paid, "notice_indemnity_due").amount == Decimal("3469.88")
    assert tfr_quota(paid) - tfr_quota(just) == Decimal("239.67")
