"""The additional sickness contribution of the pubblici esercizi.

INPS circ. 71/1985: 0.77% of the INPS taxable pay, on the employer alone.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.contribution.sick_pay_supplement.services import (
    EMPLOYER_COMPONENT,
    with_sick_pay_supplement,
)
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.sector.loaders import load_year_rules

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput

_RULES = load_year_rules(2026, TaxSector.TERZIARIO, 20)
_BREAKDOWN = ContributionBreakdown(Decimal(190), Decimal(580), ())


def _inp(regime: str | None, rules: object = _RULES) -> _AmountsInput:
    return cast("_AmountsInput", SimpleNamespace(sick_pay_regime=regime, rules=rules))


def test_the_regime_of_the_ccnl_adds_its_rate_to_the_employer() -> None:
    """0.77% of 2,000 is 15.40: 580 + 15.40, the worker unchanged."""
    cut = with_sick_pay_supplement(_inp("pubblici_esercizi"), _BREAKDOWN, Decimal(2000))

    assert cut.employer == Decimal("595.40")
    assert cut.employee == Decimal(190)
    (component,) = cut.components
    assert (component.name, component.base, component.rate, component.amount) == (
        EMPLOYER_COMPONENT,
        Decimal(2000),
        Decimal("0.0077"),
        Decimal("15.40"),
    )


@pytest.mark.parametrize(
    "inp",
    [_inp(None), _inp("pubblici_esercizi", SimpleNamespace(inps=None))],
    ids=["no-regime", "domestic-rules"],
)
def test_without_a_regime_or_inps_rates_nothing_is_added(inp: _AmountsInput) -> None:
    """The breakdown is the one given."""
    assert with_sick_pay_supplement(inp, _BREAKDOWN, Decimal(2000)) is _BREAKDOWN


def test_a_regime_the_year_has_no_rate_for_is_a_data_error() -> None:
    """The CCNL and the INPS table must agree."""
    with pytest.raises(DataIntegrityError) as error:
        with_sick_pay_supplement(_inp("spettacolo"), _BREAKDOWN, Decimal(2000))

    assert str(error.value) == (
        "INPS rates of 2026: no sick_pay_supplements entry for the regime "
        "'spettacolo' the CCNL names"
    )
