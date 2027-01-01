"""EBAN of the operai agricoli e florovivaisti, art. 7 (CCNL 23 May 2022).

FLAI text, sha256
49ae5803f2081985a0e1a10f64e9019e1b999e808da9d3681eaab24c3dee674c, PDF p. 11:
"0,30 per cento della retribuzione imponibile ai fini previdenziali per gli
operai a tempo indeterminato; 0,60 per cento [...] per gli operai a tempo
determinato".  March 2026, hand-computed:

- OTI Area3: 991.85 and a 26th of it for San Giuseppe, 38.15: 1,030.00 x 0.30% =
  3.09; solidarity 10%: 0.309, 0.31.
- OTI Area3 hired in 2023: one increment of 9.89 (art. 54), 1,001.74 x 27 / 26 =
  1,040.27 x 0.30% = 3.12; solidarity 0.31.
- OTI Area3 with a contratto provinciale paying 169.00 above the minimo
  (territorial element): 1,160.85 x 27 / 26 = 1,205.50 x 0.30% = 3.62;
  solidarity 0.36.
- Apprentice Area1 (counted as an OTI, Allegato 10): 1,458.61 x 27 / 26 =
  1,514.71 x 0.30% = 4.54; solidarity 0.45.
- OTD Area3, 100 hours: 991.85 x 100 / 169 = 586.89 and the terzo elemento
  586.89 x 30.44% = 178.65; (586.89 + 178.65) x 0.60% = 4.59324, 4.59
  (on the hours alone 3.52); solidarity 0.459, 0.46.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    Permanent,
)

_FUNDS = {
    f.code: f
    for f in load_ccnl("operai-agricoli-florovivaisti").parameters.health_funds
}


@pytest.mark.parametrize(
    ("contract", "oti", "otd"),
    [
        (Permanent(), False, True),
        (Apprentice(months_elapsed=1), False, True),
        (FixedTerm(), True, False),
    ],
    ids=["permanent", "apprentice", "fixed-term"],
)
def test_each_rate_covers_its_contracts(
    contract: Permanent | FixedTerm | Apprentice, oti: bool, otd: bool
) -> None:
    """The OTI fund leaves out the fixed terms, the OTD fund the others."""
    assert _FUNDS["eban"].excludes_contract(contract) is oti
    assert _FUNDS["eban_otd"].excludes_contract(contract) is otd


def test_a_fund_for_every_contract_leaves_none_out() -> None:
    """Neither permanent_only nor fixed_term_only: every contract is covered."""
    fund = _FUNDS["eban"].model_copy(update={"permanent_only": False})
    assert not fund.fixed_term_only
    assert not fund.excludes_contract(FixedTerm())
    assert not fund.excludes_contract(Permanent())
