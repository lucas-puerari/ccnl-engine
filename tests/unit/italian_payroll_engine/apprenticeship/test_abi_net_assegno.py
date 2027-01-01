"""ABI art. 36: the assegno temporaneo "corrispondente, al netto".

3A1 from 1 March 2026: tabellare 2,742.34, Area unificata 2,479.45.  From
the 19th month the apprentice is paid 2,742.34 x 0.964397 = 2,644.70,
whose taxable pay after the apprentice rate (5.84% + 0.067%) equals the
qualified worker's after 9.19% + 0.067%: 2,488.48 each.  The first 18
months pay the Area unificata whole.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice

_ABI = load_ccnl("bancari-abi")
_SHARE = Decimal("0.964397")


def _chain(months: int) -> tuple[Decimal, Decimal | None, str | None]:
    chain, share, level = _apprentice_chain(
        _ABI,
        _ABI.level_by_code("3A1"),
        Apprentice(months_elapsed=months),
        count=1,
        roles=frozenset(),
        as_of=date(2026, 3, 1),
    )
    return chain.base, share, level


@pytest.mark.census("bancari-abi")
def test_the_first_18_months_pay_the_level_below_whole() -> None:
    """Month 17: Area unificata 2,479.45, no share."""
    assert _chain(17) == (Decimal("2479.45"), None, "1e2A")


@pytest.mark.census("bancari-abi")
def test_from_the_19th_month_the_share_gives_the_qualified_net() -> None:
    """Month 18 onward: the 3A1 tabellare at the share 0.964397."""
    assert _chain(18) == (Decimal("2742.34"), _SHARE, "3A1")
    gross = (Decimal("2742.34") * _SHARE).quantize(Decimal("0.01"))
    qualified = Decimal("2742.34") * (1 - Decimal("0.0919") - Decimal("0.00067"))
    apprentice = gross * (1 - Decimal("0.0584") - Decimal("0.00067"))
    assert abs(qualified - apprentice) < Decimal("0.01")
