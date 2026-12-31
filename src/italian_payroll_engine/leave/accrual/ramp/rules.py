"""The new-hire ramp of a permit bucket: who it reaches and the months it reads."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.plan.rules import plan_months

if TYPE_CHECKING:
    from italian_payroll_engine.leave.accrual.models import AccrualFacts
    from italian_payroll_engine.leave.permit.models import PermitRules
    from italian_payroll_engine.leave.permit.ramp.models import NewHireRamp, RampStep

__all__ = ["ramp_applies", "ramp_factor", "ramp_months", "step_share"]

_ONE = Decimal(1)


def ramp_applies(ramp: NewHireRamp, facts: AccrualFacts) -> bool:
    """Return whether the new-hire ramp reaches the worker of ``facts``.

    Pubblici esercizi art. 114 c. 5: the ramp "si applica anche ai contratti
    a tempo determinato ad esclusione dei contratti [...] di cui
    all'articolo 89 e [...] all'articolo 90".

    Returns:
        ``True`` for a ramp that covers the employer, reaches a role the
        worker holds when it is kept to some, and does not spare a seasonal
        or peak fixed term the worker is known to have.
    """
    if not ramp.covers(facts.headcount, facts.subsector):
        return False
    if ramp.whole_from and plan_months(ramp.whole_from, facts.roles) is None:
        return False
    return not (ramp.seasonal_terms_excluded and facts.seasonal_term)


def ramp_months(ramp: NewHireRamp, facts: AccrualFacts, months: int) -> int:
    """Return the months of service the new-hire ramp reads (art. 114 c. 6).

    Returns:
        The months since the hire, or the recognised seniority
        (``SeniorityFact``) when the ramp counts it and it is longer.
    """
    seniority = facts.seniority_months
    if not ramp.sector_seniority or seniority is None:
        return months
    return max(months, seniority)


def step_share(steps: tuple[RampStep, ...], months: int | None) -> Decimal:
    """Return the share of the last step ``months`` of service reached.

    Returns:
        The share of the first step when the months are not known.
    """
    if months is None:
        return steps[0].share
    return [s for s in steps if s.service_months_min <= months][-1].share


def ramp_factor(
    permit: PermitRules, facts: AccrualFacts, months: int | None
) -> tuple[Decimal, bool]:
    """Return the share of the yearly hours a ramp leaves, and whether exact.

    Returns:
        1 once the apprenticeship of a CCNL with apprentice shares is over
        (Commercio art. 53: "in misura pari al 100% dal termine del periodo
        di apprendistato", not the new-hire ramp again), else the
        share of the half of an apprentice's apprenticeship, else the
        step of the entry ramp of a worker on the entry pay, else of the
        new-hire ramp that reaches the worker (its first step, inexactly,
        without a hire date; inexactly when an unknown seasonal term could
        spare it), else 1.
    """
    shares = permit.apprentice_shares
    if shares is not None and facts.apprenticeship_over:
        return _ONE, True
    if shares is not None and facts.apprentice_half is not None:
        return shares[int(facts.apprentice_half)], True
    if facts.entry_pay and permit.entry_ramp:
        return step_share(permit.entry_ramp, months), months is not None
    ramp = permit.ramp
    if ramp is None or not ramp_applies(ramp, facts):
        return _ONE, True
    if facts.hired_on is None or months is None:
        return ramp.steps[0].share, False
    end = plan_months(ramp.whole_from, facts.roles)
    over = end is not None and months >= end
    served = ramp_months(ramp, facts, months)
    share = _ONE if over else ramp.share(facts.hired_on, served)
    unknown = ramp.seasonal_terms_excluded and facts.seasonal_term is None
    return share, not (unknown and share < _ONE)
