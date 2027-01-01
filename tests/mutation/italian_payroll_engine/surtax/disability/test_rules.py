"""Regional disability rate on the taxpayer's whole income."""

from decimal import Decimal

from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.surtax.disability.rules import regional_due
from italian_payroll_engine.surtax.table.models import (
    DisabilityRate,
    RegionaleEntry,
    SurtaxBracket,
)

_ENTRY = RegionaleEntry(
    brackets=(SurtaxBracket(up_to=None, rate=Decimal("0.0123")),),
    disability_rate=DisabilityRate(rate=Decimal("0.009"), up_to=Decimal(50000)),
)
_DISABLED = FamilyComposition(taxpayer_disabled=True)


def test_disability_rate_multiplies_whole_income_and_rounds() -> None:
    """21,927.83 at 0.9% is 197.35047, rounded to 197.35 euro."""
    expected = Decimal("197.35")
    amount, _ = regional_due(Decimal("21927.83"), _ENTRY, _DISABLED)
    assert amount == expected


def test_taxpayer_disability_rate_is_final() -> None:
    """The taxpayer's own disability provision is applied, not left open."""
    _, final = regional_due(Decimal(10000), _ENTRY, _DISABLED)
    assert final is True
