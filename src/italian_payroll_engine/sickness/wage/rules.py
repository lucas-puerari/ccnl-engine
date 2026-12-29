"""The contractual daily wage a permanent operaio's sickness target is of.

Cooperative agricole art. 63: "80% della somma dei salari giornalieri
tabellari, nazionale ed integrativo, relativi alla qualifica di
appartenenza, in vigore al 1° febbraio dell'anno in corso"; art. 60 (PDF p.
110): the salario of an operaio a tempo indeterminato is the national
"Minimo contrattuale conglobato" and the "Salario integrativo fissato in
sede di contratto di II livello", and "la paga giornaliera si ottiene
dividendo quella mensile per 26".  The employer states the salario
integrativo as a second-level element (``EmployerProfile.
second_level_elements``), the one the OTD terzo elemento reads.  The
salario medio convenzionale of an OTD is provincial and not derived: the
episode states it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["derived_wages"]

_DAYS = Decimal(26)
_REFERENCE_MONTH = 2


def derived_wages(
    ctx: RunContext, rules: SicknessRules | None, *, fixed_term: bool
) -> dict[int, Decimal]:
    """Return the contractual daily wage of 1 February of the run's year.

    The national monthly minimum of the level and the second-level elements
    in force on that day, divided by 26, in the proportion of a part-time
    worker's pay to the full-time pay.

    Returns:
        ``{year: wage}`` for a permanent worker under a CCNL target on the
        contractual wage; empty for a fixed-term worker, another rule, or a
        level without a minimum on that day.
    """
    if rules is None or not rules.reference_wage_base or fixed_term:
        return {}
    year = ctx.cp.year
    day = date(year, _REFERENCE_MONTH, 1)
    period = ctx.contract.level.base_salary.period_at(day)
    if period is None or period.value is None:
        return {}
    level_code = ctx.request.level_code
    integrative = sum(
        (
            e.monthly
            for e in ctx.request.employer.second_level_elements
            if e.applies_to(level_code, day)
        ),
        Decimal(0),
    )
    full = ctx.full_time_chain.base
    ratio = Decimal(1) if full == 0 else ctx.regular_chain.base / full
    return {year: money((period.value + integrative) * ratio / _DAYS)}
