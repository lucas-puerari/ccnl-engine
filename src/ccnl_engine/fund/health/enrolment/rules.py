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
a notice.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.proration.hourly_rules import hourly_ratio
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

__all__ = ["JOINED_BEFORE_UNSTATED", "enrolment_fee", "first_enrolment_notice"]

#: Code of the notice of a first-enrolment fee charged without knowing it.
JOINED_BEFORE_UNSTATED = "fund_first_enrolment_unknown"

_ZERO = Decimal(0)
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def enrolment_fee(fund: ContractualFund, ctx: RunContext) -> Decimal:
    """Return the fee the run charges for ``fund``.

    Returns:
        The fee of the day of hiring, of a part-timer when the fund sets
        one, in a run (not an extra month) of the month of hiring; zero
        otherwise, before the fee applied, for an unknown hiring and for a
        first-enrolment fee of a fund the worker joined before.
    """
    fee, period = fund.enrolment_fee, ctx.request.employment_period
    if fee is None or period is None or ctx.run_kind in _EXTRA_KINDS:
        return _ZERO
    hired, day = period.started_on, ctx.contract.tctx.competence
    if (hired.year, hired.month) != (day.year, day.month):
        return _ZERO
    if fee.first_only and fund.code in (ctx.request.funds_joined_before or ()):
        return _ZERO
    weekly, full = ctx.request.weekly_hours, ctx.request.full_time_weekly_hours
    series = fee.employer
    if fee.part_time is not None and hourly_ratio(weekly, full) < 1:
        series = fee.part_time
    if series.period_at(hired) is None:
        return _ZERO
    return series.value_at(hired)


def first_enrolment_notice(
    funds: tuple[ContractualFund, ...], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the first-enrolment fees the run charges unasked.

    Returns:
        A provisional, non-blocking notice naming the funds, when
        ``Employment.funds_joined_before`` is not stated; nothing otherwise.
    """
    if ctx.request.funds_joined_before is not None:
        return ()
    named = [
        f.code
        for f in funds
        if f.enrolment_fee is not None
        and f.enrolment_fee.first_only
        and enrolment_fee(f, ctx)
    ]
    if not named:
        return ()
    return (
        CalculationIssue(
            code=JOINED_BEFORE_UNSTATED,
            message=(
                f"the funds {', '.join(named)} charge a fee at the first "
                "enrolment of the worker only: it is charged as if this were "
                "the first; state Employment.funds_joined_before"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact="funds_joined_before",
            capability="contractual_funds",
            blocks=False,
        ),
    )
