"""Sanedil, the national health fund of the Edilizia ANCE operai and impiegati.

Level 2, Milano, March 2026.  Operaio, 160 hours: 0.60% of the minimo, the
ex contingenza and the EDR of the hours, (7.56 + 2.99 + 0.06)
x 160 = 1,697.60, plus the indennità territoriale 1.35 x 160 = 216.00:
1,913.60 x 0.60% = 11.48, and the INPS solidarity 10% of it, 1.15.  On 100
hours the floor of 120 hours: (1,834.07 / 173 + 1.35) x 120 = 1,434.19,
8.61 and 0.86.  Impiegato: 0.26% of minimo, contingenza, EDR and premio di
produzione 215.94, 2,050.01 x 0.26% = 5.33 and 0.53.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.fund.health.default.policies import (
    by_default,
    default_notice,
)
from italian_payroll_engine.fund.health.models import ContractualFund, FundAmount
from italian_payroll_engine.period.services import bundled_repository


def _fund(**kwargs: object) -> ContractualFund:
    provenance = (
        bundled_repository().load_ccnl("edilizia-ance").parameters.health_funds[0]
    ).provenance
    values: dict[str, object] = {
        "code": "f",
        "description": "f",
        "employer": _amount(),
        "provenance": provenance,
    } | kwargs
    return ContractualFund(**values)  # type: ignore[arg-type]


def _amount() -> FundAmount:
    sanedil = bundled_repository().load_ccnl("edilizia-ance").parameters.health_funds
    employer = sanedil[0].employer
    assert employer is not None
    return employer


def test_a_fund_paid_by_default_is_no_choice() -> None:
    """A fund paid by default has no group and no element held by another."""
    with pytest.raises(ValidationError, match="paid by default"):
        _fund(default_paid=True, group="g")
    with pytest.raises(ValidationError, match="paid by default"):
        _fund(default_paid=True, alternative_in="other")


@pytest.mark.parametrize("term", ["group", "alternative_in", "alternative"])
def test_a_fund_on_statement_is_no_choice(term: str) -> None:
    """Nothing is owed in the place of a fund only the employer can name."""
    value = _amount() if term == "alternative" else "other"
    with pytest.raises(ValidationError, match="on_statement has no alternative"):
        _fund(on_statement=True, **{term: value})


def test_a_fund_paid_by_default_may_owe_an_element() -> None:
    """Farmacie art. 49: kept when the employer states funds without it."""
    fund = _fund(default_paid=True, alternative=_amount())

    assert by_default((fund,), None) == (fund,)
    assert by_default((fund,), frozenset()) == (fund,)


def test_the_funds_by_default() -> None:
    """Kept unless the employer states funds without them; noticed unstated."""
    default, owed = _fund(code="d", default_paid=True), _fund(code="o")
    funds = (default, owed)

    assert by_default(funds, None) == funds
    assert by_default(funds, frozenset()) == (owed,)
    assert by_default(funds, frozenset({"d"})) == funds
    assert default_notice(funds, frozenset({"d"})) == ()
    assert default_notice((owed,), None) == ()
    (notice,) = default_notice(funds, None)
    assert notice.message.startswith("the funds d are paid by default")
