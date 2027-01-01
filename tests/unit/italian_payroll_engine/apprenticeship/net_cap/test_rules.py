"""The apprentice net cap on the lower contributions (Turismo art. 58 c. 3).

Qualified worker 2,000.00 at 9.19%: 1,816.20 after contributions; the
ceiling of an apprentice at 5.84% is 1,816.20 / 0.9416 = 1,928.84...

- an apprentice at 95%, 1,900.00: 1,900 x 0.9416 = 1,789.04 < 1,816.20,
  no reduction;
- an apprentice paid 1,950.00 (an individual element): 21.16 over the
  ceiling (1,950.00 - 1,928.8445 = 21.1555 -> 21.16), taken off the base.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.apprenticeship.net_cap.rules import capped_on_contributions
from italian_payroll_engine.compensation.element.types import (
    ApprenticeshipScaling,
    MonthlyPayChain,
)

_APPRENTICE, _ORDINARY = Decimal("0.0584"), Decimal("0.0919")
_QUALIFIED = MonthlyPayChain(
    base=Decimal("2000.00"), seniority=Decimal(0), allowances=()
)
_SCALING = ApprenticeshipScaling(Decimal("0.95"), ("base_salary",), ())


def test_the_ccnl_percentage_never_reaches_the_cap() -> None:
    """95% of the qualified pay stays under the ceiling: nothing changes."""
    chain = MonthlyPayChain(
        base=Decimal("1900.00"), seniority=Decimal(0), allowances=()
    )
    capped, scaling = capped_on_contributions(
        chain, _SCALING, _QUALIFIED, _APPRENTICE, _ORDINARY
    )
    assert capped is chain
    assert scaling.net_cap_reduction == 0


def test_the_excess_over_the_ceiling_is_taken_off_the_base() -> None:
    """1,950.00 is 21.16 over the 1,928.84 ceiling."""
    chain = MonthlyPayChain(
        base=Decimal("1950.00"), seniority=Decimal(0), allowances=()
    )
    capped, scaling = capped_on_contributions(
        chain, _SCALING, _QUALIFIED, _APPRENTICE, _ORDINARY
    )
    assert scaling.net_cap_reduction == Decimal("21.16")
    assert capped.base == Decimal("1928.84")
    assert capped.base * (1 - _APPRENTICE) <= Decimal("2000.00") * (1 - _ORDINARY)


def test_seniority_counts_towards_the_apprentice_gross() -> None:
    """At zero rates, 1,950 base plus 100 seniority exceeds 2,000 by 50."""
    chain = MonthlyPayChain(base=Decimal(1950), seniority=Decimal(100), allowances=())
    capped, scaling = capped_on_contributions(
        chain, _SCALING, _QUALIFIED, Decimal(0), Decimal(0)
    )
    assert capped.base == Decimal(1900)
    assert capped.seniority == Decimal(100)
    assert scaling.net_cap_reduction == Decimal(50)


def test_a_pay_at_the_ceiling_is_kept() -> None:
    """An excess that rounds to zero leaves the chain alone."""
    chain = MonthlyPayChain(
        base=Decimal("1928.84"), seniority=Decimal(0), allowances=()
    )
    capped, _ = capped_on_contributions(
        chain, _SCALING, _QUALIFIED, _APPRENTICE, _ORDINARY
    )
    assert capped is chain
