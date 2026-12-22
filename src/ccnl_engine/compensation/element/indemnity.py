"""The monthly pay the termination indemnities are measured on.

The indemnity of the leave left at the termination (D.Lgs. 66/2003 art. 10
c. 2) and the notice indemnity (art. 2118 c.c., on the pay of art. 2121)
read the monthly pay of the chain: its base, seniority and the cash
allowances, with the value of a benefit in kind the CCNL counts in the
"retribuzione globale di fatto" (``Allowance.in_global_pay``; art. 2121 c. 3
c.c.: "Fa parte della retribuzione anche l'equivalente del vitto e
dell'alloggio dovuto al prestatore di lavoro"), but an allowance whose
CCNL already includes its incidence on every institute
(``Allowance.indemnity_relevant`` false: Autoferrotranvieri EDR 2024,
"comprensivo dell'incidenza su tutti gli istituti diretti,
indiretti e differiti di legge e di contratto").
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.compensation.element.types import MonthlyPayChain

__all__ = ["indemnity_allowances"]


def indemnity_allowances(chain: MonthlyPayChain) -> Decimal:
    """Return the allowances of ``chain`` the termination indemnities read.

    Returns:
        The rounded sum of the cash allowances and of the benefits in kind
        ``in_global_pay``, less those not ``indemnity_relevant``.
    """
    read = (
        v
        for a, v in chain.allowances
        if (not a.in_kind or a.in_global_pay) and a.indemnity_relevant
    )
    return money(sum(read, Decimal(0)))
