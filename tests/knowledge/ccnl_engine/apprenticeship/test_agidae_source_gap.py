"""The signed 2024 AGIDAE PDF omits the incorporated apprenticeship annex."""

from datetime import date

import pytest

from ccnl_engine.apprenticeship.rules import _apprentice_chain
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.inputs import Apprentice
from ccnl_engine.errors import OutOfScopeError


def test_unverified_schedule_cannot_pay_either_destination() -> None:
    """L1's 2026 tabellare is EUR 1,686.20: 90% = 1,517.58; 100% = 1,686.20.

    Those month-11 and month-13 amounts follow the *old* annex only; the signed
    2024 PDF does not confirm the rates, so neither amount may be paid as an
    apprentice. L4 additionally mixes Area Prima ATA and teaching posts.
    """
    ccnl = load_ccnl("scuole-private-agidae")
    assert not ccnl.apprenticeship
    for level in ("L1", "L4"):
        for months in (10, 12):
            with pytest.raises(OutOfScopeError):
                _apprentice_chain(
                    ccnl,
                    ccnl.level_by_code(level),
                    Apprentice(months_elapsed=months),
                    0,
                    frozenset(),
                    date(2026, 9, 1),
                )
