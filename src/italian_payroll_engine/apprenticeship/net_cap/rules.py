"""The apprentice net cap on the lower contributions (Turismo art. 58 c. 3).

"La retribuzione netta dell'apprendista non potrà superare - per effetto
delle minori trattenute contributive - la retribuzione netta del lavoratore
non apprendista di analogo livello" (Federalberghi art. 58 c. 3,
Confesercenti art. 66 c. 4): the apprentice's pay less its employee
contributions may not exceed the qualified worker's pay of the same level
less the ordinary employee contributions.  The comparison is on the
contributions alone, as the clause says, not on the taxes.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import (
        ApprenticeshipScaling,
        MonthlyPayChain,
    )

__all__ = ["capped_on_contributions"]

_ONE = Decimal(1)
_ZERO = Decimal(0)


def _gross(chain: MonthlyPayChain) -> Decimal:
    return chain.base + chain.seniority + chain.allowances_total


def capped_on_contributions(
    chain: MonthlyPayChain,
    scaling: ApprenticeshipScaling,
    qualified: MonthlyPayChain,
    apprentice_rate: Decimal,
    ordinary_rate: Decimal,
) -> tuple[MonthlyPayChain, ApprenticeshipScaling]:
    """Return the apprentice's chain capped at the qualified worker's net.

    Returns:
        ``chain`` unchanged when its pay less ``apprentice_rate`` stays
        within the qualified pay less ``ordinary_rate``; else the chain with
        its base salary lowered by the excess grossed up at the apprentice
        rate, and the scaling recording the reduction.
    """
    ceiling = _gross(qualified) * (_ONE - ordinary_rate) / (_ONE - apprentice_rate)
    excess = money(_gross(chain) - ceiling)
    if excess <= _ZERO:
        return chain, scaling
    return (
        replace(chain, base=chain.base - excess),
        replace(scaling, net_cap_reduction=excess),
    )
