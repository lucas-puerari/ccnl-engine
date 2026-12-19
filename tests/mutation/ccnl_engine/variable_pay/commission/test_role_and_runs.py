"""Alimentaristi cooperative, protocollo V.P.: the commission average by role.

Art. 2: the tredicesima of the viaggiatore o piazzista "terrà conto della
media mensile" of the commissions; art. 5 gives the 14th its own base.
Levels 2 and 3 hold other workers too: only the role viaggiatore_piazzista
takes the average, and only in the tredicesima.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.errors import MissingRequiredFactError
from ccnl_engine.variable_pay.commission.rules import (
    COMMISSION_AVERAGE,
    with_commission_average,
)

_CCNL = load_ccnl("alimentaristi-cooperative-e016")
_VP = frozenset({"viaggiatore_piazzista"})


def _codes(run: str, roles: frozenset[str], average: Decimal | None) -> set[str]:
    ccnl = with_commission_average(_CCNL, "2", run, average, roles)
    (level,) = (lv for lv in ccnl.levels if lv.code == "2")
    return {a.code for a in level.fixed_allowances}


@pytest.mark.census("alimentaristi-cooperative-e016")
def test_the_tredicesima_of_a_vp_holds_the_average() -> None:
    """A V.P. of level 2 is paid the average in the tredicesima."""
    assert COMMISSION_AVERAGE in _codes("thirteenth", _VP, Decimal("300.00"))


@pytest.mark.parametrize(
    ("run", "roles"),
    [("fourteenth", _VP), ("thirteenth", frozenset()), ("regular", _VP)],
    ids=["fourteenth", "not-a-vp", "regular"],
)
def test_no_average_outside_the_tredicesima_of_a_vp(
    run: str, roles: frozenset[str]
) -> None:
    """The 14th, a worker without the role and a regular run take none."""
    assert COMMISSION_AVERAGE not in _codes(run, roles, Decimal("300.00"))


def test_a_vp_tredicesima_needs_the_average() -> None:
    """Without the stated average the V.P. tredicesima is refused."""
    with pytest.raises(MissingRequiredFactError, match="commission_average"):
        _codes("thirteenth", _VP, None)
