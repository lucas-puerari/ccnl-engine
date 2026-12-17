"""The quota una tantum a fund charges the employer at the enrolment.

Pubblici esercizi FIPE art. 186 c. 3-4: "All'atto dell'iscrizione è dovuta
al fondo una quota una tantum pari a quindici euro per ciascun iscritto"
(eight for a part-timer); art. 153 c. 3: Qu.A.S. "quota costitutiva una
tantum [...] euro 340,00"; Commercio art. 107: 247.90 EUR "da corrispondere
una sola volta all'atto dell'iscrizione", 38 more from 2009.  The engine
charges the fee in the run of the month of hiring, with the employer share
of that month; a worker who joins the fund later, as a quadro promoted, is
not seen and the caller posts the fee.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.proration.hourly_rules import hourly_ratio
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.fund.health.models import ContractualFund
    from ccnl_engine.period.context.services import RunContext

__all__ = ["enrolment_fee"]

_ZERO = Decimal(0)
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def enrolment_fee(fund: ContractualFund, ctx: RunContext) -> Decimal:
    """Return the fee the run charges for ``fund``.

    Returns:
        The fee of the day of hiring, of a part-timer when the fund sets
        one, in a run (not an extra month) of the month of hiring; zero
        otherwise, before the fee applied and for an unknown hiring.
    """
    fee, period = fund.enrolment_fee, ctx.request.employment_period
    if fee is None or period is None or ctx.run_kind in _EXTRA_KINDS:
        return _ZERO
    hired, day = period.started_on, ctx.contract.tctx.competence
    if (hired.year, hired.month) != (day.year, day.month):
        return _ZERO
    weekly, full = ctx.request.weekly_hours, ctx.request.full_time_weekly_hours
    series = fee.employer
    if fee.part_time is not None and hourly_ratio(weekly, full) < 1:
        series = fee.part_time
    if series.period_at(hired) is None:
        return _ZERO
    return series.value_at(hired)
