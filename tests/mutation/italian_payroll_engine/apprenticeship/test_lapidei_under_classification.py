"""Lapidei industria, renewal of 3 May 2013: the apprentice's entry level.

March 2026 base salaries: E 1,375.70, D 1,492.31, C 1,582.64.

- to D (18 months): one level below for the whole of it, E 1,375.70;
- to C (36 months): two levels below for the first half, E 1,375.70; one
  below for the second, D 1,492.31; C 1,582.64 in the last six months
  (from month 30).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice

_LAPIDEI = load_ccnl("lapidei-industria")


@pytest.mark.census("lapidei-industria")
@pytest.mark.parametrize(
    ("destination", "months", "base", "level"),
    [
        ("D", 0, "1375.70", "E"),
        ("D", 17, "1375.70", "E"),
        ("C", 17, "1375.70", "E"),
        ("C", 18, "1492.31", "D"),
        ("C", 29, "1492.31", "D"),
        ("C", 30, "1582.64", "C"),
    ],
)
def test_the_entry_level_by_month(
    destination: str, months: int, base: str, level: str
) -> None:
    """The base salary of the level the month of the apprenticeship pays."""
    chain, share, paid = _apprentice_chain(
        _LAPIDEI,
        _LAPIDEI.level_by_code(destination),
        Apprentice(months_elapsed=months),
        count=0,
        roles=frozenset(),
        as_of=date(2026, 3, 1),
    )
    assert (chain.base, share, paid) == (Decimal(base), None, level)


def test_the_apprentice_net_cap_and_the_level_increments_are_recorded() -> None:
    """The net cap of the same page, the increments of the entry level."""
    assert _LAPIDEI.parameters.apprentice_net_cap is not None
    increments = _LAPIDEI.parameters.seniority_increments
    assert increments is not None
    assert increments.apprentice_level_amount
    assert increments.apprentice_amount is None
