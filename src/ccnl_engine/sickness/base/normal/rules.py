"""The part of an INPS indemnity a CCNL sets against the top-up.

Logistica art. 63 A c. 14: "si prende in considerazione unicamente la parte
di indennità afferente la normale retribuzione globale mensile di cui
all'art. 61 del CCNL comma 1 punti 1, 2, 3, 4 e 6": the minimum, the
seniority and the individual increases.  The rest of the indemnity is not
set against the employer's share: the ratei of the extra months in the daily
base, the elements of a second-level agreement (point 5) and the other
elements of the CCNL (points 7 to 10: mensa, function allowance, EDR, EPA).
Points 4 and 6, for workers in service before 1991, are not modelled.

Autoscuole art. 23 D cc. 3-5 counts the part of the whole monthly pay,
"aumentata figurativamente dall'incidenza contributiva a carico del
dipendente", leaves the part of the overtime to the worker, and withholds
that of the ratei "all'atto del loro pagamento": here with the top-up of the
month, for the same yearly pay.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.sickness.base.inputs import InpsSicknessBase
from ccnl_engine.sickness.base.normal.types import CountedIndemnity
from ccnl_engine.sickness.base.rules import stated_base

if TYPE_CHECKING:
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.sickness.models import SicknessEpisode
    from ccnl_engine.sickness.term.rules import SicknessTerms

__all__ = ["counted_share", "episode_share", "normal_share", "ratei_share"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
#: Divisor of a month worked in full (INPS circ. 134368/1981 point 11.2).
_CALENDAR_DAYS = 30


def _normal_pay(chain: MonthlyPayChain) -> Decimal:
    """Return the minimum, the seniority and the individual elements.

    Returns:
        Their monthly sum, of the elements an absence deducts.
    """
    individual = (
        value
        for allowance, value in chain.allowances
        if allowance.individual and allowance.absence_relevant and not allowance.in_kind
    )
    return chain.base + chain.seniority + sum(individual, _ZERO)


def normal_share(chain: MonthlyPayChain) -> Decimal:
    """Return the share of the normal pay in the monthly pay.

    Returns:
        The normal pay over the pay an absence deducts, ``1`` without pay.
    """
    monthly = chain.base + chain.seniority + chain.absence_total
    return _normal_pay(chain) / monthly if monthly else _ONE


def counted_share(
    chain: MonthlyPayChain, stated: InpsSicknessBase | None, rmgg: Decimal | None
) -> Decimal:
    """Return the share of an INPS indemnity that stands for the normal pay.

    The stated pay of the month before is taken at the share of the normal
    pay, never above it: contractual overtime in it is not normal pay.

    Args:
        chain: Pay chain of a fully employed month.
        stated: The pay of the month before, as the event states it.
        rmgg: The daily base INPS pays on, the ratei of the extra months
            included; ``None`` when the indemnity is of the daily pay alone.

    Returns:
        The daily normal pay over ``rmgg``; :func:`normal_share` when either
        is not known.
    """
    share = normal_share(chain)
    if stated is None or not rmgg:
        return share
    pay = min(stated.theoretical_pay * share, _normal_pay(chain))
    return pay / Decimal(stated.paid_days or _CALENDAR_DAYS) / rmgg


def ratei_share(
    chain: MonthlyPayChain,
    stated: InpsSicknessBase | None,
    rmgg: Decimal | None,
    employee_rate: Decimal,
) -> Decimal:
    """Return the share of an INPS indemnity for the monthly pay and the ratei.

    The part of the ratei is taken at one less the worker's INPS rate: the
    top-up of the net pay grosses up the whole share, and the ratei count at
    their own amount.  The pay of the month before above the monthly pay
    (overtime) stays with the worker (Autoscuole art. 23 D c. 4).

    Args:
        chain: Pay chain of a fully employed month.
        stated: The pay of the month before, as the event states it.
        rmgg: The daily base INPS pays on, the ratei included; ``None`` when
            the indemnity is of the daily pay alone.
        employee_rate: The worker's INPS rate.

    Returns:
        The counted share, ``1`` without a stated pay.
    """
    if stated is None or not rmgg:
        return _ONE
    monthly = chain.base + chain.seniority + chain.absence_total
    days = Decimal(stated.paid_days or _CALENDAR_DAYS)
    ratei = rmgg - stated.theoretical_pay / days
    pay = min(stated.theoretical_pay, monthly) / days
    return (pay + ratei * (_ONE - employee_rate)) / rmgg


def episode_share(
    episode: SicknessEpisode,
    terms: SicknessTerms,
    chain: MonthlyPayChain,
    inps_base: Decimal | None,
    counted: CountedIndemnity,
) -> Decimal:
    """Return the share of the INPS indemnity of ``episode`` the CCNL counts.

    Returns:
        ``1`` for the whole indemnity; else :func:`counted_share` or
        :func:`ratei_share` of the pay the episode, or the one it continues,
        states, without one of the general rule :func:`normal_share` or ``1``.
    """
    if counted is CountedIndemnity.WHOLE:
        return _ONE
    stated = stated_base(episode, terms)
    base = None if stated is None else stated[0]
    general = base if isinstance(base, InpsSicknessBase) else None
    if counted is CountedIndemnity.NORMAL_PAY:
        return counted_share(chain, general, inps_base)
    return ratei_share(chain, general, inps_base, terms.employee_rate)
