"""The clause that places a fixed term below its level."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.term.models import (
    FixedTermEntryPay,
    TermComporto,
)

_RULE = load_ccnl("comunicazione-artigianato-confartigianato").fixed_term_entry_pay


def _clause(
    below: tuple[int, ...], comporto: tuple[tuple[int, int], ...] = (), months: int = 24
) -> FixedTermEntryPay:
    assert _RULE is not None
    return FixedTermEntryPay(
        levels_below=below,
        max_months=months,
        comporto=tuple(TermComporto(months_until=m, days=d) for m, d in comporto),
        provenance=_RULE.provenance,
    )


@pytest.mark.parametrize("below", [(1, 2), (2, 2), (1, 0), (2, 3, 1), (2,)])
def test_the_parts_rise_to_the_level(below: tuple[int, ...]) -> None:
    """Equal, lower or ordinary parts are refused, and a single one."""
    with pytest.raises(ValidationError, match=r"levels_below"):
        _clause(below)
    assert _clause((3, 2, 1)).levels_below == (3, 2, 1)


@pytest.mark.parametrize(
    "comporto", [((24, 150), (12, 120)), ((12, 120), (12, 150)), ((12, 120),)]
)
def test_the_comporto_rises_to_the_longest_term(
    comporto: tuple[tuple[int, int], ...],
) -> None:
    """Out of order, twice the same length or short of 24 months."""
    with pytest.raises(ValidationError, match="comporto must rise in months_until up"):
        _clause((2, 1), comporto)
    assert _clause((2, 1)).comporto == ()
    assert len(_clause((2, 1), ((12, 120), (24, 150))).comporto) == 2
