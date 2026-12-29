"""Which fixed terms a permanent-only fund enrols, and their idle months.

The worker on a fixed term joins the fund by a written request at the
hiring (``Employment.fund_opt_ins`` names the fund): without it, or an
unstated choice, the fixed term stays out of the fund as the CCNL leaves
it.  An initial term (``FixedTerm.term_ends_on``, else the stated end of
the employment) not longer than the months of the clause is not enrolled;
an unknown term is, on the worker's request.  At the end the worker bears
the whole contribution of the months of the calendar year left after the
month of the end (worker-favourable reading of "i periodi dell'anno non
lavorati": the months before the hiring are not covered by the fund).  The
year is the calendar year, the plain sense of "anno": the fund may count its
own, and the run of the end says so (:func:`idle_year_notice`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.fund.contractual.policies import falls_short

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["IDLE_YEAR", "idle_months", "idle_year_notice", "opted_in_fixed_term"]

#: Code of the notice of the year a fund counts the months not worked in.
IDLE_YEAR = "fund_idle_months_calendar_year"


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
    if not _charged_at_the_end(fund, ctx):
        return Decimal(0)
    return Decimal(12 - ctx.contract.tctx.competence.month)


def _charged_at_the_end(fund: ContractualFund, ctx: RunContext) -> bool:
    """Return whether the run ends a fixed term that bears its idle months.

    Returns:
        True in the run of the month of the end of a fixed term, of a fund
        that charges the months not worked.
    """
    rule, period = fund.fixed_term_opt_in, ctx.request.employment_period
    if (
        rule is None
        or not rule.idle_months_charged
        or not isinstance(ctx.request.contract_type, FixedTerm)
        or period is None
    ):
        return False
    end, day = period.ended_on, ctx.contract.tctx.competence
    return end is not None and (end.year, end.month) == (day.year, day.month)


def idle_year_notice(
    funds: tuple[ContractualFund, ...], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the year the months not worked are counted in.

    Returns:
        A provisional notice that does not block, naming the ``funds`` paid
        whose months not worked the run of the end withholds, in the
        calendar year; nothing otherwise.
    """
    named = [f.code for f in funds if _charged_at_the_end(f, ctx)]
    if not named:
        return ()
    return (
        CalculationIssue(
            code=IDLE_YEAR,
            message=(
                f"the worker bears the contribution of {', '.join(named)} for the "
                "months of the year not worked: the amount shown counts the months "
                "from the end to December; ask the fund whether its own year ends "
                "in another month"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            capability="contractual_funds",
            blocks=False,
        ),
    )
