"""Which workers a health fund covers, by contract, length, hours and choice."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hourly.base.rules import hourly_elements
from italian_payroll_engine.compensation.hourly.services import run_percentages
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.fund.health.models import cassa_edile_share
from italian_payroll_engine.fund.health.probation.rules import arrears_months
from italian_payroll_engine.variable_pay.piecework.element.rules import (
    with_contractual_profit,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.fund.health.services import FundOutcome
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "cassa_edile_inps_delta",
    "event_cassa_share",
    "fund_rate_base",
    "with_opt_ins",
]

_FACT = "fund_opt_ins"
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


def fund_rate_base(ctx: RunContext, fund: ContractualFund, *, ratei: bool) -> Decimal:
    """Return the pay a rate of ``fund`` is read on.

    ``minimum``: the paid minimo and the allowances the fund names in
    ``rate_allowances`` (and the ``rate_individual`` elements), with the
    ratei of the extra months a termination settles for the shares
    (``ratei``) of a fund due on them, on at least ``minimum_hours`` of a
    worker paid by the hour.  ``monthly_pay``: the whole cash pay of the run,
    seniority, every cash allowance and the percentages a worker paid by
    the hour earns on the hours (Operai agricoli art. 7: EBAN on the
    "retribuzione imponibile ai fini previdenziali", which holds the terzo
    elemento of the OTD).  ``listed_pay``: the monthly pay a clause lists,
    seniority and every cash allowance but the ``unlisted_allowances``, with
    the ratei of the extra months a termination settles and the months of a
    probation the fund goes back over (Logistica art. 66, FASC).
    ``inps_pay``: every element of the run in its INPS base, overtime,
    bonuses and settled ratei included (Portieri art. 6 c. 6: "quella di cui
    all'imponibile previdenziale, omnicomprensiva").

    Returns:
        The base, not rounded.
    """
    chain = ctx.chain
    if fund.rate_base == "monthly_pay":
        hourly = sum((p.amount for p in run_percentages(ctx)), Decimal(0))
        return chain.base + chain.seniority + chain.allowances_total + hourly
    if fund.rate_base == "inps_pay":
        return ctx.inps_pay
    if fund.rate_base == "listed_pay":
        return _listed_pay(ctx, fund)
    base = _fund_minimum(ctx, fund, chain.base) + _counted(ctx, fund, chain)
    if ratei and fund.extra_months:
        base += base * _settled_ratei(ctx)
    floor, basis = fund.minimum_hours, ctx.proration.hourly
    if floor is None or basis is None or basis.hours is None:
        return base
    if basis.hours + (basis.holiday_hours or Decimal(0)) >= floor:
        return base
    return _hourly_base(ctx, fund) * floor


def _fund_minimum(ctx: RunContext, fund: ContractualFund, paid: Decimal) -> Decimal:
    """Return the minimum for a fund, separate from the current allowances.

    Returns:
        The paid minimum or its scaled historical equivalent.
    """
    frozen = fund.frozen_minimum
    if frozen is None:
        return paid
    level, day = ctx.contract.level, ctx.contract.tctx.competence
    return frozen.paid_amount(day, level.code, level.base_salary.value_at(day), paid)


def _counted(ctx: RunContext, fund: ContractualFund, chain: MonthlyPayChain) -> Decimal:
    """Return the allowances of ``chain`` a rate of ``fund`` is read on.

    Returns:
        Those the fund names and, when it reads the paga base di fatto, the
        individual elements, a piecework profit up to the least of the CCNL.
    """
    if fund.rate_individual:
        contract = ctx.contract
        chain = with_contractual_profit(
            chain,
            contract.ccnl,
            contract.level.code,
            ctx.request.roles,
            contract.tctx.competence,
        )
    counted = (
        value
        for a, value in chain.allowances
        if a.code in fund.rate_allowances or (fund.rate_individual and a.individual)
    )
    return sum(counted, Decimal(0))


def _settled_ratei(ctx: RunContext) -> Decimal:
    """Return the extra months settled at termination, as a share of one month.

    They bear the rate as the extra-month runs of the same ratei would.

    Returns:
        The twelfths of every extra month settled on the run.
    """
    shares = (s.max_fraction * s.months * s.scale for s in ctx.settlements)
    return sum(shares, Decimal(0)) / 12


def _listed_pay(ctx: RunContext, fund: ContractualFund) -> Decimal:
    """Return the monthly pay of the run, less the unlisted allowances.

    Returns:
        The pay of the run, with that of the ratei of the extra months and
        of the months of the probation the run charges.
    """
    chain, out = ctx.chain, fund.unlisted_allowances
    left_out = sum((v for a, v in chain.allowances if a.code in out), Decimal(0))
    pay = chain.base + chain.seniority + chain.allowances_total - left_out
    ratei = _settled_ratei(ctx) if fund.extra_months else Decimal(0)
    return pay * (1 + ratei + arrears_months(ctx, fund))


def _hourly_base(ctx: RunContext, fund: ContractualFund) -> Decimal:
    """Return the full-time hourly base of the elements a rate is read on.

    Returns:
        The minimo and the ``rate_allowances`` of the full-time chain over
        the hourly divisor, plus the hourly rate of a named allowance paid
        by the hour (the provincial indennità territoriale di settore).
    """
    day = ctx.contract.tctx.competence
    full, codes = ctx.full_time_chain, fund.rate_allowances
    monthly = _fund_minimum(ctx, fund, full.base) + _counted(ctx, fund, full)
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
    if chosen is None:
        return True if fund.default_opt_in else None
    return fund.code in chosen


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
    fund, with a missing-fact issue, a notice when the fund is joined by a
    request (``ContractualFund.default_opt_out``).

    Returns:
        The outcome of ``post`` on the funds the worker stays in.
    """
    choice = {f.code: _opted_in(f, ctx) for f in funds if f.code in paid}
    kept = tuple(f for f in funds if choice.get(f.code, True))
    outcome = post(ctx, kept, paid)
    unstated = [f for f in funds if choice.get(f.code, True) is None]
    unknown = sorted(f.code for f in unstated if not f.default_opt_out)
    outside = sorted(f.code for f in unstated if f.default_opt_out)
    issues = [
        *([_unknown_choice(unknown)] if unknown else []),
        *([_not_enrolled(outside)] if outside else []),
    ]
    return replace(outcome, issues=(*outcome.issues, *issues)) if issues else outcome


def _not_enrolled(codes: list[str]) -> CalculationIssue:
    """Return the notice of the funds the worker is read as not having joined.

    Legno arredamento art. 57 bis: the fund "potrà raccogliere le adesioni
    dei lavoratori" and the firm pays "per gli iscritti" alone.

    Returns:
        A notice: the payslip stays payable.
    """
    return CalculationIssue(
        code="fund_opt_ins_unstated",
        message=(
            f"the worker joins the funds {', '.join(codes)} by a request and none "
            "is stated: paid as a worker not enrolled, nothing is posted for them; "
            "state Employment.fund_opt_ins when enrolled"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=_FACT,
        capability="contractual_funds",
        blocks=False,
    )


def _unknown_choice(unknown: list[str]) -> CalculationIssue:
    """Return the issue of the funds whose choice the run cannot read.

    Returns:
        An incomplete, blocking issue of the missing fact.
    """
    return CalculationIssue(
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
