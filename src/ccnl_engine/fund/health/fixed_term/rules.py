"""Which fixed terms a permanent-only fund enrols, and their idle months.

The worker on a fixed term joins the fund by a written request at the
hiring (``Employment.fund_opt_ins`` names the fund): without it, or an
unstated choice, the fixed term stays out of the fund as the CCNL leaves
it.  An initial term (``FixedTerm.term_ends_on``, else the stated end of
the employment) not longer than the months of the clause is not enrolled;
an unknown term is, on the worker's request.  At the end the worker bears
the whole contribution of the months of the calendar year left after the
month of the end (worker-favourable reading of "i periodi dell'anno non
lavorati": the months before the hiring are not covered by the fund).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.fund.contractual.policies import falls_short

if TYPE_CHECKING:
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

__all__ = ["idle_months", "opted_in_fixed_term"]


def opted_in_fixed_term(
    fund: ContractualFund,
    contract_type: object,
    period: EmploymentPeriod | None,
    opt_ins: frozenset[str] | None,
) -> bool:
    """Return whether a fixed term joined a permanent-only fund on request.

    Returns:
        True when the fund admits fixed terms on request, the contract is a
        fixed term, the worker named the fund and its initial term, when
        known, is longer than the months of the clause.
    """
    rule = fund.fixed_term_opt_in
    if rule is None or not isinstance(contract_type, FixedTerm):
        return False
    if opt_ins is None or fund.code not in opt_ins:
        return False
    if period is None:
        return True
    end = contract_type.term_ends_on or period.ended_on
    return end is None or not falls_short(
        period.started_on, end, rule.initial_months_over, over=True
    )


def idle_months(fund: ContractualFund, ctx: RunContext) -> Decimal:
    """Return the months of the year after the end a fixed term bears.

    Returns:
        The months from the one after the end to December, in the run of
        the month of the end of a fixed term of a fund that charges them;
        zero otherwise (a permanent worker owes nothing for them).
    """
    rule, period = fund.fixed_term_opt_in, ctx.request.employment_period
    if (
        rule is None
        or not rule.idle_months_charged
        or not isinstance(ctx.request.contract_type, FixedTerm)
        or period is None
    ):
        return Decimal(0)
    end, day = period.ended_on, ctx.contract.tctx.competence
    if end is None or (end.year, end.month) != (day.year, day.month):
        return Decimal(0)
    return Decimal(12 - end.month)
