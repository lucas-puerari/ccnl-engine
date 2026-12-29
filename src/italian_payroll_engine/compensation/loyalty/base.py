"""The pay a loyalty award is a share of, and the service it counts.

Most clauses value the award on the full monthly pay of the run chain.  A
clause that enumerates its items (BCC art. 102: "stipendio; scatto di
anzianità; importo ex ristrutturazione per ogni scatto di anzianità;
assegno ex differenza valore scatto; assegno ex differenza tabelle;
speciale indennità per vice direttori di Azienda ed indennità per
personale preposto a succursale") lists the allowance codes it takes in
``LoyaltyPremium.base_allowances``: the minimo and the seniority always
count, any other allowance of the chain does not.

A clause counted on a career apart from the service of the increments
(BCC art. 102: "25 anni di anzianità di servizio complessivamente maturati
nel movimento") reads ``SeniorityFact.career_months`` when the caller
states it, else the recognised service months.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.sunday_holiday.rules import monthly_pay
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
    from italian_payroll_engine.seniority.inputs import SeniorityFact

__all__ = ["award_pay", "counted_months"]

_ZERO = Decimal(0)


def award_pay(chain: MonthlyPayChain, clause: LoyaltyPremium) -> Decimal:
    """Return the monthly pay the award of ``clause`` is a share of.

    Returns:
        The full monthly pay of the chain without ``base_allowances``;
        else the minimo, the seniority and the allowances whose code the
        clause lists.
    """
    codes = clause.base_allowances
    if codes is None:
        return monthly_pay(chain, frozenset())
    listed = sum((v for a, v in chain.allowances if a.code in codes), _ZERO)
    return money(chain.base + chain.seniority + listed)


def counted_months(seniority: SeniorityFact, clause: LoyaltyPremium, day: date) -> int:
    """Return the months of service the milestone of ``clause`` counts.

    Returns:
        The stated career months on ``day`` for a ``career`` clause that
        has them, else the recognised service months on ``day``.
    """
    if clause.service_basis == "career":
        career = seniority.career_months_at(day)
        if career is not None:
            return career
    return seniority.months_at(day)
