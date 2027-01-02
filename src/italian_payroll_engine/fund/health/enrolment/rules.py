"""The quota una tantum a fund charges the employer at the enrolment.

Pubblici esercizi FIPE art. 186 c. 3-4: "All'atto dell'iscrizione è dovuta
al fondo una quota una tantum pari a quindici euro per ciascun iscritto"
(eight for a part-timer); art. 153 c. 3: Qu.A.S. "quota costitutiva una
tantum [...] euro 340,00"; Commercio art. 107: 247.90 EUR "da corrispondere
una sola volta all'atto dell'iscrizione", 38 more from 2009.  The engine
charges the fee in the run of the month of hiring, with the employer share
of that month; a worker who joins the fund later, as a quadro promoted, is
not seen and the caller posts the fee.

A fee owed at the first enrolment only (``EnrolmentFee.first_only``) is not
charged for a worker an earlier employer enrolled, whom
``Employment.funds_joined_before`` states; not stated, the run charges it with
a notice.  No fee at all is owed for a fund ``Employment.funds_paid_this_year``
names: the first employer of the year paid it and enrolled the worker.

A fee owed when the firm first joins the fund (``EnrolmentFee.firm_joining``)
is charged for the staff in the month ``EmployerProfile.funds_joined_on``
states.  Not stated, the run of the month of hiring charges none, with a
notice of the amount: most firms joined before the hiring.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.hourly.rules import hourly_ratio
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.fund.health.alternative.rules import paid_codes
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "FIRM_JOINING_UNSTATED",
    "JOINED_BEFORE_UNSTATED",
    "enrolment_fee",
    "first_enrolment_notice",
    "paid_by_employer",
]

#: Code of the notice of a first-enrolment fee charged without knowing it.
JOINED_BEFORE_UNSTATED = "fund_first_enrolment_unknown"
#: Code of the notice of a fee owed only if the firm joins the fund now.
FIRM_JOINING_UNSTATED = "fund_firm_joining_unknown"

_ZERO = Decimal(0)
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def enrolment_fee(fund: ContractualFund, ctx: RunContext) -> Decimal:
    """Return the fee the run charges for ``fund``.

    Returns:
        The fee of the day of hiring (of the day the firm joined, for a
        ``firm_joining`` fee), of a part-timer when the fund sets one, in a
        run (not an extra month) of that month; zero otherwise, before the
        fee applied, for an unknown day and for a first-enrolment fee of a
        fund the worker joined before.
    """
    fee = fund.enrolment_fee
    if fee is None:
        return _ZERO
    if fee.firm_joining:
        return _due(fund, ctx, ctx.request.employer.funds_joined_on.get(fund.code))
    return _due(fund, ctx, _hired(ctx))


def paid_by_employer(fund: ContractualFund, ctx: RunContext) -> bool:
    """Whether the employer pays ``fund``, and so its fee.

    Returns:
        True for a fund the employer names, or with nothing in its place, or
        paid by default when it names none.
    """
    return fund.code in paid_codes((fund,), ctx.request.employer.contractual_funds)


def _hired(ctx: RunContext) -> date | None:
    """Return the day of hiring.

    Returns:
        The day, ``None`` when unknown.
    """
    period = ctx.request.employment_period
    return None if period is None else period.started_on


def _due(fund: ContractualFund, ctx: RunContext, joined: date | None) -> Decimal:
    """Return the fee of an enrolment on ``joined``.

    Returns:
        The fee in a run of the month of ``joined``, zero otherwise.
    """
    fee, day = fund.enrolment_fee, ctx.contract.tctx.competence
    if fee is None or joined is None or ctx.run_kind in _EXTRA_KINDS:
        return _ZERO
    if (joined.year, joined.month) != (day.year, day.month):
        return _ZERO
    if fee.first_only and fund.code in (ctx.request.funds_joined_before or ()):
        return _ZERO
    if fund.code in (ctx.request.funds_paid_this_year or ()):
        return _ZERO
    weekly, full = ctx.request.weekly_hours, ctx.request.full_time_weekly_hours
    series = fee.employer
    if fee.part_time is not None and hourly_ratio(weekly, full) < 1:
        series = fee.part_time
    if series.period_at(joined) is None:
        return _ZERO
    return series.value_at(joined)


def first_enrolment_notice(
    funds: tuple[ContractualFund, ...], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Return the notices of the fees that depend on an unstated fact.

    Only the funds the employer pays are named: an unpaid one owes its element.

    Returns:
        Provisional, non-blocking notices with the amounts: of the
        first-enrolment fees charged while ``Employment.funds_joined_before``
        is not stated, and of the fees not charged in the month of hiring
        while ``EmployerProfile.funds_joined_on`` does not name the fund.
    """
    charged: list[tuple[str, Decimal]] = []
    open_: list[tuple[str, Decimal]] = []
    for fund in funds:
        fee = fund.enrolment_fee
        if fee is None:
            continue
        if not paid_by_employer(fund, ctx):
            continue
        joined = ctx.request.employer.funds_joined_on
        if fee.firm_joining and fund.code not in joined:
            open_.append((fund.code, _due(fund, ctx, _hired(ctx))))
        elif fee.first_only and ctx.request.funds_joined_before is None:
            charged.append((fund.code, enrolment_fee(fund, ctx)))
    return (
        *_notice(
            JOINED_BEFORE_UNSTATED,
            "funds_joined_before",
            charged,
            "at the first enrolment of the worker only: charged as if this were "
            "the first; state Employment.funds_joined_before",
        ),
        *_notice(
            FIRM_JOINING_UNSTATED,
            "funds_joined_on",
            open_,
            "when the firm first joins, for its staff of that month: not charged, "
            "as if the firm had joined before; state "
            "EmployerProfile.funds_joined_on",
        ),
    )


def _notice(
    code: str, fact: str, fees: list[tuple[str, Decimal]], text: str
) -> tuple[CalculationIssue, ...]:
    """Return one notice of the ``fees`` above zero.

    Returns:
        The notice naming each fund and its fee; nothing without a fee.
    """
    named = ", ".join(f"{fund} ({fee:.2f} EUR)" for fund, fee in fees if fee)
    if not named:
        return ()
    return (
        CalculationIssue(
            code=code,
            message=f"a fund charges the employer a fee, {named}, {text}",
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact=fact,
            capability="contractual_funds",
            blocks=False,
        ),
    )
