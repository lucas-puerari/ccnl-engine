"""The renewal increment inside the allowances the renewal created or raised.

Agenzia delle Entrate circ. 2/E of 24 February 2026 (par. 1) puts under the
5% the "incrementi retributivi, previsti dai rinnovi contrattuali
interessati, che confluiscono nella retribuzione diretta, vale a dire le
dodici mensilità della retribuzione, la tredicesima e la quattordicesima
mensilità".  A renewal can place them outside the minimo: Logistica 2024
created an allowance beside it, and an allowance measured on the minimo rises
with it.  The renewal names both (``RenewalAgreement.allowances``); a run
holds their increment only when its pay chain has them, so an allowance of
twelve months gives none to an extra month.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.supplement.rules import counts
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.renewal_minimum.models import (
        RenewalAllowance,
    )

__all__ = ["allowance_increment"]

_ZERO = Decimal(0)


def allowance_increment(
    chain: MonthlyPayChain, minimum: Decimal, named: Iterable[RenewalAllowance]
) -> Decimal:
    """Return the renewal increment inside the allowances of ``chain``.

    The whole of an allowance the renewal created is an increment.  One
    measured on the minimo holds the share its own base holds, so part time,
    proration and an apprentice percentage need no rule here.

    Args:
        chain: The pay of the run.
        minimum: The increment inside the minimo of ``chain``.
        named: The allowances the renewals of the regime name.

    Returns:
        The sum of the increments, each to the cent.
    """
    entries = tuple(named)
    codes = {entry.code for entry in entries}
    created = {entry.code for entry in entries if entry.created}
    held = {item.code: paid for item, paid in chain.allowances if item.code in created}
    # A rate counts other allowances: theirs first, wherever the level lists them.
    for allowance, paid in sorted(
        chain.allowances, key=lambda pair: pair[0].percentage_rate is not None
    ):
        if allowance.code not in codes or allowance.code in held:
            continue
        increment, base = _measured_on(allowance, paid, chain, minimum, held)
        held[allowance.code] = money(paid * increment / base) if base else _ZERO
    return sum(held.values(), _ZERO)


def _measured_on(
    allowance: Allowance,
    paid: Decimal,
    chain: MonthlyPayChain,
    minimum: Decimal,
    held: dict[str, Decimal],
) -> tuple[Decimal, Decimal]:
    """Return the increment inside the base of ``allowance``, and that base.

    An allowance with tables of its own (Commercio, 5% of the minimo by
    level) is on the minimo alone; one with a rate also on the elements its
    percentage counts and, where it says so, on the seniority, which holds no
    increment.  A rate that leaves out a fixed part of the minimo bears whole
    on the increment.

    Returns:
        The two amounts.
    """
    increment, base = minimum, chain.base
    if allowance.percentage_rate is None:
        return increment, base
    for item, value in chain.allowances:
        if counts(allowance, item):
            increment += held.get(item.code, _ZERO)
            base += value
    if allowance.percentage_include_seniority:
        base += chain.seniority
    if allowance.percentage_leaves_out is not None:
        return increment * allowance.percentage_rate, paid
    return increment, base
