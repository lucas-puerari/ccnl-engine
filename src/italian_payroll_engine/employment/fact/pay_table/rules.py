"""The notice of a pay table chosen without the sub-sector of the employer.

A CCNL may print a pay table of its own for the firms of a sub-sector
(``Level.base_salary_by_subsector``: Industria turistica, the travel firms).
A run whose employer states no sub-sector is paid the general table, and the
result names the sub-sectors whose table has another amount for the level.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.subsector.validators import SUBSECTOR_FACT

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["pay_table_issue"]


def pay_table_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a general pay table paid without the sub-sector.

    Returns:
        A provisional notice that does not block the payment when the employer
        states no sub-sector and the table of at least one gives the level
        another base salary on the competence date; else ``None``.
    """
    if ctx.request.employer.subsector is not None and not ctx.defaulted_subsector:
        return None
    day = ctx.contract.tctx.competence
    level = ctx.contract.level
    general = level.base_salary.period_at(day)
    apart = sorted(
        name
        for name, table in level.base_salary_by_subsector.items()
        if general is not None
        and (own := table.period_at(day)) is not None
        and own.value not in {None, general.value}
    )
    if not apart:
        return None
    return CalculationIssue(
        code="pay_table_subsector_default",
        capability="base_salary",
        message=(
            "the CCNL has another pay table for some sub-sectors "
            f"({', '.join(apart)}) and the employer states none: the level is "
            "paid the craft table for its material; a small or medium firm "
            "must state legno_pmi or lapidei_pmi in EmployerProfile.subsector"
            if ctx.defaulted_subsector
            else "the CCNL has another pay table for some sub-sectors "
            f"({', '.join(apart)}) and the employer states none: the level is "
            "paid the general table; an employer of one of them has to state it "
            "in EmployerProfile.subsector"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=SUBSECTOR_FACT,
        blocks=False,
    )
