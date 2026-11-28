"""The decision of the una tantum a run pays from the CCNL data.

:func:`~ccnl_engine.compensation.una_tantum.rules.una_tantum_events` pays
the una tantum of the month as arrears; the run also records its own
decision, so the capability ``una_tantum`` is traced.  It is provisional
while the readings of the agreement are the open limitation
:data:`~ccnl_engine.compensation.una_tantum.rules.UNA_TANTUM`; with them
stated it is final, or incomplete when the run does not state the
employment period that settles the months owed, or the months of the
covered period its clause takes off.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.una_tantum.rules import (
    reductions_missing,
    una_tantum_events,
    unsourced,
)
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.decision.rules import _ccnl_rule

if TYPE_CHECKING:
    from ccnl_engine.compensation.una_tantum.models import UnaTantum
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["CAPABILITY", "una_tantum_decisions"]

#: Capability of the una tantum of a renewal.
CAPABILITY = "una_tantum"


def _status(
    request: PeriodCalculationRequest, met: tuple[UnaTantum, ...]
) -> tuple[CalculationStatus, str | None]:
    """Return the status of the decision and the reason that overrides it.

    Returns:
        Provisional on the path of the limitation; incomplete, with its
        reason, when the employment period or the months the covered period
        lost are not stated; final otherwise.
    """
    if unsourced(met):
        return CalculationStatus.PROVISIONAL, None
    if request.employment_period is None:
        return CalculationStatus.INCOMPLETE, "una_tantum_employment_period_missing"
    if reductions_missing(request, met):
        return CalculationStatus.INCOMPLETE, "una_tantum_reduced_months_missing"
    return CalculationStatus.FINAL, None


def una_tantum_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Trace the una tantum the run meets.

    Returns:
        One decision with the amount paid, nil when the employment is not
        owed it; none in a month without an installment.
    """
    request, ccnl = ctx.request, ctx.contract.ccnl
    events, met = una_tantum_events(request, ccnl, ctx.payment.run_id.kind)
    if not met:
        return ()
    status, reason = _status(request, met)
    rule, version = _ccnl_rule(ccnl, request.period_id.year)
    amount = sum((event.amount for event in events), Decimal(0))
    return (
        CalculationDecision(
            capability=CAPABILITY,
            status=status,
            reason_code=reason
            or ("contractual_una_tantum" if events else "una_tantum_not_owed"),
            rule=f"{rule}:parameters.una_tantum[{met[0].code}]",
            rule_version=version,
            source=met[0].provenance.location,
            inputs={"una_tantum": ",".join(una.code for una in met)},
            amount=amount,
        ),
    )
