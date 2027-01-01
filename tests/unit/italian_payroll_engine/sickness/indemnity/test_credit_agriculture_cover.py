"""INPS sickness cover of the credit and agricultural staff.

INPS circ. 136/2007 allegato 2: the credit and insurance operai pay the
sickness contribution (2,55), the impiegati none (p. 23); the agricultural
impiegati none (p. 21).  Quadri follow the impiegati (L. 190/1985 art. 2).
An apprentice is insured whatever the sector.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates

_RATES = load_sick_pay_rates()


@pytest.mark.parametrize(
    ("sector", "category", "contract", "covered"),
    [
        ("credito", "impiegato", "permanent", False),
        ("credito", "quadro", "permanent", False),
        ("credito", "operaio", "permanent", True),
        ("agricoltura", "impiegato", "permanent", False),
        ("agricoltura", "quadro", "fixed_term", False),
        ("agricoltura", "operaio", "permanent", True),
        ("credito", "impiegato", "apprentice", True),
        ("credito", None, "permanent", None),
    ],
)
def test_the_category_settles_the_cover(
    sector: str, category: str | None, contract: str, covered: bool | None
) -> None:
    """A stated category resolves the cover; an unknown one stays unknown."""
    assert _RATES.covers(sector, category, contract) is covered
