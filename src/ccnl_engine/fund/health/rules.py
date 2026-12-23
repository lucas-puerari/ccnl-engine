"""Which workers a health fund covers, by contract, length, hours and choice."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.hourly.base import hourly_elements
from ccnl_engine.compensation.hourly.services import run_percentages
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.employment.period.causes import TerminationCause
from ccnl_engine.fund.contractual.policies import falls_short
from ccnl_engine.fund.health.fixed_term.rules import opted_in_fixed_term
from ccnl_engine.fund.health.models import cassa_edile_share

if TYPE_CHECKING:
    from collections.abc import Callable

    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.fund.health.services import FundOutcome
    from ccnl_engine.period.context.services import RunContext

__all__ = [
    "PARTIAL_YEAR_VARIANT",
    "cassa_edile_inps_delta",
    "event_cassa_share",
    "excluded",
    "fund_rate_base",
    "partial_year_paths",
    "with_opt_ins",
    "yearly_share",
]

_FACT = "fund_opt_ins"
#: Day of January after which an enrolment owes twelfths (FIA reg. art. 6).
_ENROLMENT_DAY = 10
#: Variant of the CCNL limitation on a yearly fund in a year served in part.
PARTIAL_YEAR_VARIANT = "health_fund_partial_year"
_Funds = tuple["ContractualFund", ...]


def cassa_edile_inps_delta(
    employer: Decimal, employee: Decimal, share: Decimal
) -> Decimal:
    """Return how the sums paid to a Cassa Edile move the INPS base.

    L. 153/1969 art. 12 c. 6 subjects "le somme a carico del datore di
    lavoro e del lavoratore versate alle predette casse ad altro titolo" to
    contributions on ``share`` (15%) of their amount: the worker share,
    withheld from a pay already in the base in full, leaves it and comes
    back at the share, as the employer share enters at it (the special rule
    of the Casse edili, not c. 4 lett. f, which keeps a worker share to a
    fund in the base in full).  A sum outside the share (``share`` zero: no
    Cassa Edile, a line its Cassa leaves out, the quote di adesione
    contrattuale) leaves the base as it is, the worker share in full.

    Returns:
        ``(employer + employee) * share - employee`` when ``share`` is
        positive, else zero; unrounded.
    """
    if share <= 0:
        return Decimal(0)
    return (employer + employee) * share - employee


def event_cassa_share(ctx: RunContext) -> Decimal:
    """Return the share of a stated bilateral fund contribution in the INPS base.

    Only the operai are enrolled with the Cassa Edile: an impiegato's, or a
    worker's of no stated category, ``BilateralFundEvent`` is no sum paid
    to the Cassa (L. 153/1969 art. 12 c. 6).

    Returns:
        The CCNL ``cassa_edile_inps_base_share`` on the competence day for
        an operaio, else zero.
    """
    if ctx.worker_category is not WorkerCategory.OPERAIO:
        return Decimal(0)
    return cassa_edile_share(
        ctx.contract.ccnl.parameters.cassa_edile_inps_base_share,
        ctx.contract.tctx.competence,
    )


def excluded(fund: ContractualFund, ctx: RunContext) -> bool:
    """Return whether the fund leaves the worker of the run out.

    A permanent-only fund leaves out the other contracts but a fixed term
    enrolled on the worker's request (:func:`opted_in_fixed_term`), a fund of
    ``provinces`` the work elsewhere or unstated, one of ``subsectors`` the
    other employers; a fixed term whose stated end comes before
    ``minimum_fixed_term_months``, a part-timer below ``minimum_weekly_hours``
    and, for a fund that ``excludes_probation``, a month starting within the
    probation are left out too, the months counted within the year of the run
    with ``fixed_term_months_in_year``.  A fixed term without an end is covered.

    Returns:
        True when the worker is not covered.
    """
    request = ctx.request
    if fund.excludes_contract(request.contract_type) and not opted_in_fixed_term(
        fund, request.contract_type, request.employment_period, request.fund_opt_ins
    ):
        return True
    elsewhere = (
        fund.provinces is not None and request.work_province not in fund.provinces
    )
    if elsewhere or not fund.covers_subsector(request.employer.subsector):
        return True
    hours, minimum = request.weekly_hours, fund.minimum_weekly_hours
    if minimum is not None and hours is not None and Decimal(hours.value) < minimum:
        return True
    period, months = request.employment_period, fund.minimum_fixed_term_months
    if (
        fund.excludes_probation
        and period is not None
        and period.probation_until is not None
        and ctx.contract.tctx.competence <= period.probation_until
    ):
        return True
    if (
        months is None
        or not isinstance(request.contract_type, FixedTerm)
        or period is None
        or period.ended_on is None
    ):
        return False
    start, end = period.started_on, period.ended_on
    if fund.fixed_term_months_in_year:
        year = ctx.contract.tctx.competence.year
        start, end = max(start, date(year, 1, 1)), min(end, date(year, 12, 31))
    return falls_short(start, end, months, over=fund.fixed_term_over_months)


def fund_rate_base(ctx: RunContext, fund: ContractualFund, *, ratei: bool) -> Decimal:
    """Return the pay a rate of ``fund`` is read on.

    ``minimum``: the paid minimo and the allowances the fund names in
    ``rate_allowances``, with the ratei of the extra months a termination
    settles for the shares (``ratei``) of a fund due on them, on at least
    ``minimum_hours`` of a worker paid by the hour.  ``monthly_pay``: the
    whole cash pay of the run,
    seniority, every cash allowance and the percentages a worker paid by
    the hour earns on the hours (Operai agricoli art. 7: EBAN on the
    "retribuzione imponibile ai fini previdenziali", which holds the terzo
    elemento of the OTD).

    Returns:
        The base, not rounded.
    """
    chain = ctx.chain
    if fund.rate_base == "monthly_pay":
        hourly = sum((p.amount for p in run_percentages(ctx)), Decimal(0))
        return chain.base + chain.seniority + chain.allowances_total + hourly
    named = (v for a, v in chain.allowances if a.code in fund.rate_allowances)
    base = chain.base + sum(named, Decimal(0))
    if ratei and fund.extra_months and ctx.settlements:
        # The ratei of the extra months settled at termination bear the rate
        # as the extra-month runs of the same ratei would.
        shares = (s.max_fraction * s.months * s.scale for s in ctx.settlements)
        base += base * sum(shares, Decimal(0)) / 12
    floor, basis = fund.minimum_hours, ctx.proration.hourly
    if floor is None or basis is None or basis.hours is None:
        return base
    if basis.hours + (basis.holiday_hours or Decimal(0)) >= floor:
        return base
    return _hourly_base(ctx, fund) * floor


def _hourly_base(ctx: RunContext, fund: ContractualFund) -> Decimal:
    """Return the full-time hourly base of the elements a rate is read on.

    Returns:
        The minimo and the ``rate_allowances`` of the full-time chain over
        the hourly divisor, plus the hourly rate of a named allowance paid
        by the hour (the provincial indennità territoriale di settore).
    """
    day = ctx.contract.tctx.competence
    full, codes = ctx.full_time_chain, fund.rate_allowances
    monthly = full.base + sum(
        (v for a, v in full.allowances if a.code in codes), Decimal(0)
    )
    divisor = ctx.contract.ccnl.parameters.hourly_divisor.value_at(day)
    return monthly / divisor + hourly_elements(full, day, lambda a: a.code in codes)


def _opted_in(fund: ContractualFund, ctx: RunContext) -> bool | None:
    """Whether the worker stays in ``fund``, by the choice it asks from a day.

    Returns:
        ``True`` when the fund asks no choice on the run or the worker pays
        its worker share, ``False`` when not, ``None`` when not stated.
    """
    start = fund.opt_in_from
    if start is None or ctx.contract.tctx.competence < start:
        return True
    chosen = ctx.request.fund_opt_ins
    return None if chosen is None else fund.code in chosen


def with_opt_ins(
    ctx: RunContext,
    funds: _Funds,
    paid: frozenset[str],
    post: Callable[
        [RunContext, tuple[ContractualFund, ...], frozenset[str]], FundOutcome
    ],
) -> FundOutcome:
    """Post the funds the employer pays, less those the worker left.

    Alimentari art. 74 quater: "Laddove il lavoratore non manifesti la
    volontà di partecipare con la propria quota al Fondo, lo stesso decade
    dall'iscrizione e cessa automaticamente la contribuzione da parte
    dell'impresa."  A worker who left a fund the employer pays has neither
    its shares nor its element; an unstated choice posts nothing for the
    fund, with a missing-fact issue.

    Returns:
        The outcome of ``post`` on the funds the worker stays in.
    """
    choice = {f.code: _opted_in(f, ctx) for f in funds if f.code in paid}
    kept = tuple(f for f in funds if choice.get(f.code, True))
    outcome = post(ctx, kept, paid)
    unknown = sorted(code for code, chosen in choice.items() if chosen is None)
    if not unknown:
        return outcome
    issue = CalculationIssue(
        code="fund_opt_ins_unknown",
        message=(
            f"the worker of the funds {', '.join(unknown)} chooses whether to "
            "pay their worker share, and without it leaves them: nothing is "
            "posted for them; state Employment.fund_opt_ins"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=_FACT,
        capability="contractual_funds",
    )
    return replace(outcome, issues=(*outcome.issues, issue))


def partial_year_paths(ctx: RunContext) -> frozenset[str]:
    """Return the limitation path of a yearly fund in a year served in part.

    A fund charged whole in named months (``charged_in_month`` or
    ``charged_in_months``) is exact for a year served whole; the run of a
    worker hired after 1 January or leaving within the year of the run
    traverses ``<ccnl id>/health_fund_partial_year`` (a limitation only
    the CCNLs that declare it report).  A fund with ``enrolment_twelfths``
    settles the hiring and the dismissal: only another end in the year
    traverses it.

    Returns:
        The path, or nothing.
    """
    period = ctx.request.employment_period
    funds = ctx.contract.ccnl.parameters.health_funds
    if period is None or not any(f.charged_yearly for f in funds):
        return frozenset()
    year = ctx.contract.tctx.competence.year
    ended = period.ended_on
    leaves = ended is not None and ended.year == year
    if all(f.enrolment_twelfths for f in funds if f.charged_yearly):
        open_end = leaves and period.ended_by is not TerminationCause.DISMISSAL
    else:
        open_end = leaves or period.started_on > date(year, 1, 1)
    if not open_end:
        return frozenset()
    return frozenset({f"{ctx.contract.ccnl.meta.ccnl_id}/{PARTIAL_YEAR_VARIANT}"})


def yearly_share(fund: ContractualFund, ctx: RunContext) -> Decimal | None:
    """Return the share of the yearly amounts the run is charged.

    Returns:
        ``None`` for a fund charged a twelfth every month; otherwise the
        share of the month (zero in a month not charged), after the hiring
        and the dismissal of a fund with ``enrolment_twelfths``.
    """
    day = ctx.contract.tctx.competence
    charged = fund.charged_on(day)
    if charged is None:
        return None
    parts = fund.yearly_parts
    share = Decimal(1) / parts if charged else Decimal(0)
    period = ctx.request.employment_period
    if not fund.enrolment_twelfths or period is None:
        return share
    start, end = period.started_on, period.ended_on
    if start.year == day.year and start > date(day.year, 1, _ENROLMENT_DAY):
        months_left = Decimal(12 - start.month)
        return months_left / 12 if day.month == start.month else Decimal(0)
    dismissed = period.ended_by is TerminationCause.DISMISSAL
    if end is not None and dismissed and (end.year, end.month) == (day.year, day.month):
        later = sum(1 for month in fund.charged_in_months if month > day.month)
        return share + Decimal(later) / parts
    return share
