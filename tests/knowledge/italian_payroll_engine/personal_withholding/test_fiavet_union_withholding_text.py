"""Fiavet signed 2019 arts. 38-41 (pp. 22-23) and 53 (p. 26).

CO.VE.L.CO. takes 0.10% each of the cash pay; a refusal leaves no worker
contribution for the employer to match. Signed union delegation instead
pays at least 1% of the January bundled minimum, on fourteen payments.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("kind", "month"),
    [("regular", 9), ("thirteenth", 12)],
    ids=["september", "christmas"],
)
def test_union_dues_use_the_january_minimum_after_a_raise(
    kind: str, month: int
) -> None:
    """Base in September and December is 1680.69, but dues are 1640.69 x 1%."""
    plain = run(kind, month, ccnl=_AGREEMENT)
    signed = run(
        kind, month, ccnl=_AGREEMENT, employment={"union_dues_from": date(2026, 1, 1)}
    )
    assert signed.period_gross == plain.period_gross
    assert plain.period_net - signed.period_net == Decimal("16.41")
    assert not any(i.item_id.startswith("union_dues_") for i in plain.pay_items)


@pytest.mark.parametrize(
    ("kind", "month"),
    [("regular", 9), ("thirteenth", 12)],
    ids=["september", "christmas"],
)
def test_covelco_uses_current_pay_and_both_shares(kind: str, month: int) -> None:
    """Current 1680.69 x .001 = 1.68 per side; opt-out leaves zero for both."""
    usual = frozenset({"ebnt", "fondo_est"})
    applied = run(
        kind,
        month,
        ccnl=_AGREEMENT,
        employer={"contractual_funds": usual | {"covelco"}},
    )
    refused = run(kind, month, ccnl=_AGREEMENT, employer={"contractual_funds": usual})
    assert amount(applied, f"covelco_2026-{month:02}-{kind}_emp") == Decimal("1.68")
    assert amount(applied, f"covelco_2026-{month:02}-{kind}_er") == Decimal("1.68")
    assert not any(i.item_id.startswith("covelco_") for i in refused.pay_items)
