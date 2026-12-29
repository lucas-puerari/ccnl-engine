"""What a yearly fund charges in the year the worker is enrolled.

Qu.A.S., Regolamento 2026 art. 3 (printed p. 8), the same words as in 2025:
"Limitatamente al primo anno di iscrizione a QuAS, il contributo annuale deve
essere versato interamente per la parte di competenza del Quadro (€ 56,00),
mentre è frazionabile quella a carico dell'Azienda (€ 390,00) come descritto
nella tabella in calce".  The table (p. 13) counts the months from the one of
the appointment up to its 15th day, from the next one after it, so an
appointment from 16 December owes the share of the worker alone.  The year is
paid at once and not given back when the employment ends (art. 3.1; operating
guide of November 2026, p. 17: "non frazionabile né rimborsabile").

So the run of the month of the enrolment charges the year: the worker's share
whole, the employer's by exact twelfths (the table rounds them to the euro, by
0.67 at most), and the other months of that year charge nothing.  From the 1
January after it the shares are charged a twelfth a month.

The enrolment is the hiring, or the passage from a level the fund does not
cover when ``SeniorityFact.promotion`` states it.  The first employer of the
year pays the year (guide, pp. 13 and 22): nothing is due when
``Employment.funds_paid_this_year`` names the fund; not stated, the run charges
the year with a notice.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.fund.health.enrolment.rules import paid_by_employer
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["YEAR_PAID_UNSTATED", "first_year_notice", "first_year_shares"]

#: Code of the notice of a year charged without knowing if it was paid before.
YEAR_PAID_UNSTATED = "fund_year_paid_before_unknown"

#: Last day of the month whose appointment counts the month itself.
_LAST_DAY = 15
_NOTHING = (Decimal(0), Decimal(0))
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def first_year_shares(
    fund: ContractualFund, ctx: RunContext
) -> tuple[Decimal, Decimal] | None:
    """Return the shares of the yearly amounts of a run in the first year.

    Returns:
        The share of the employer's amount and of the worker's, both zero in
        a month after the enrolment and for a year an earlier employer paid;
        ``None`` when the run is not in the first year of a fund with
        ``first_year_whole_from``.
    """
    enrolled, day = _enrolled_on(fund, ctx), ctx.contract.tctx.competence
    since = fund.first_year_whole_from
    if since is None or enrolled is None or enrolled < since:
        return None
    if enrolled.year != day.year:
        return None
    paid_before = fund.code in (ctx.request.funds_paid_this_year or ())
    if enrolled.month != day.month or paid_before:
        return _NOTHING
    months = 13 - enrolled.month - (enrolled.day > _LAST_DAY)
    return Decimal(months) / 12, Decimal(1)


def _enrolled_on(fund: ContractualFund, ctx: RunContext) -> date | None:
    """Return the day the worker came under the fund.

    Returns:
        The day of a stated passage from a level the fund does not cover,
        else the day of hiring; ``None`` when unknown.
    """
    seniority, period = ctx.request.seniority, ctx.request.employment_period
    passage = None if seniority is None else seniority.promotion
    if (
        passage is not None
        and fund.levels is not None
        and passage.from_level not in fund.levels
    ):
        return passage.effective_on
    return None if period is None else period.started_on


def first_year_notice(
    funds: tuple[ContractualFund, ...], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a year charged to a worker hired during it.

    Returns:
        A provisional, non-blocking notice naming the ``funds`` the employer
        pays whose year the run charges, while
        ``Employment.funds_paid_this_year`` is not stated; nothing for a
        hiring on 1 January, with no earlier employer in the year.
    """
    period = ctx.request.employment_period
    if (
        ctx.request.funds_paid_this_year is not None
        or ctx.run_kind in _EXTRA_KINDS
        or period is None
        or (period.started_on.month, period.started_on.day) == (1, 1)
        or period.started_on.year != ctx.contract.tctx.competence.year
    ):
        return ()
    named = [
        f.code
        for f in funds
        if paid_by_employer(f, ctx) and (first_year_shares(f, ctx) or _NOTHING)[1]
    ]
    if not named:
        return ()
    return (
        CalculationIssue(
            code=YEAR_PAID_UNSTATED,
            message=(
                f"{', '.join(named)}: the whole share of the worker for the "
                "year and the months left of the employer's are charged at the "
                "enrolment, as if no earlier employer had paid the year; the "
                "first employer of the year pays it and a later one owes "
                "nothing: state Employment.funds_paid_this_year"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact="funds_paid_this_year",
            capability="contractual_funds",
            blocks=False,
        ),
    )
