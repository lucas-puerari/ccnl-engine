"""INPS circ. 6/2026 par. 10: the FPLS bases and solidarity above the massimali.

A worker enrolled by 1995 paid 24,000 a month has a daily pay of 923.08
(over 26): the band from 892.01 caps the IVS base at 892 a day, 23,192 a
month, and the 808 above it pay 2.50% employer and 3% worker (20.20 and
24.24).
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.fpls.models import FplsRules
from italian_payroll_engine.contribution.fpls.rules import fpls_ivs_base, solidarity
from italian_payroll_engine.sector.loaders import load_year_rules


def _rules() -> FplsRules:
    inps = load_year_rules(2026, TaxSector.SPETTACOLO, 10).inps
    assert inps is not None
    assert inps.fpls is not None
    return inps.fpls


_FPLS = _rules()


@pytest.mark.parametrize(
    ("base", "expected"),
    [
        (Decimal(20000), Decimal(20000)),
        (Decimal(24000), Decimal(23192)),
        (Decimal(50000), Decimal(46384)),
    ],
)
def test_enrolled_by_1995_take_the_daily_massimale_of_their_band(
    base: Decimal, expected: Decimal
) -> None:
    """Up to 892 a day nothing changes; above, the band's massimale x 26."""
    assert fpls_ivs_base(base, base, ceiling_applies=False, rules=_FPLS) == expected


def test_enrolled_after_1995_keep_the_yearly_massimale() -> None:
    """The yearly massimale already capped the base."""
    capped = fpls_ivs_base(
        Decimal(24000), Decimal(5000), ceiling_applies=True, rules=_FPLS
    )
    assert capped == Decimal(5000)


def test_the_excess_pays_the_solidarity() -> None:
    """808 above the base: 3% worker, 2.50% employer."""
    parts = {
        c.name: c.amount for c in solidarity(Decimal(24000), Decimal(23192), _FPLS)
    }
    assert parts == {
        "fpls_solidarity_employee": Decimal("24.24"),
        "fpls_solidarity_employer": Decimal("20.20"),
    }


def test_no_excess_no_solidarity() -> None:
    """A base within the massimale pays none."""
    assert solidarity(Decimal(3000), Decimal(3000), _FPLS) == ()
