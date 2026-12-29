"""The months of the probation a fund charges once it is over.

Logistica art. 66 c. 6 (FASC): "non si applicano durante il periodo di prova;
superato tale periodo, le norme stesse saranno però applicate con decorrenza
dalla data di assunzione".  The first run after the probation charges the
months from the hire too, at the pay of that run: the state of the run does
not hold the pay of each earlier month.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["PROBATION_ARREARS", "arrears_months", "arrears_notice", "months_owed"]

#: Code of the notice of the months of the probation charged at its end.
PROBATION_ARREARS = "contractual_fund_probation_arrears"


def months_owed(period: EmploymentPeriod | None, day: date) -> Decimal:
    """Return the months from the hire a run of the month of ``day`` owes.

    Returns:
        Zero unless the probation ended in the month before; else the months
        from the hire to that one, the month of the hire by its days.
    """
    if period is None or period.probation_until is None:
        return Decimal(0)
    first = day.replace(day=1)
    before = (first - timedelta(days=1)).replace(day=1)
    start = period.started_on
    if not before <= period.probation_until < first:
        return Decimal(0)
    whole = (first.year - start.year) * 12 + first.month - start.month - 1
    days = monthrange(start.year, start.month)[1]
    return whole + Decimal(days - start.day + 1) / days


def arrears_months(ctx: RunContext, fund: ContractualFund) -> Decimal:
    """Return the months of the probation ``fund`` charges on the run.

    Returns:
        Zero on an extra month and for a fund that does not go back to the
        hire; else the months of :func:`months_owed`.
    """
    if ctx.run_kind is not RunKind.REGULAR or not fund.probation_arrears:
        return Decimal(0)
    day = ctx.contract.tctx.competence
    return months_owed(ctx.request.employment_period, day)


def arrears_notice(
    funds: tuple[ContractualFund, ...], ctx: RunContext
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the months of the probation charged on the run.

    Returns:
        A provisional notice that does not block, naming the funds and the
        pay the months are read on; nothing when none is charged.
    """
    named = [f.code for f in funds if arrears_months(ctx, f)]
    if not named:
        return ()
    return (
        CalculationIssue(
            code=PROBATION_ARREARS,
            message=(
                f"the probation is over and {', '.join(named)} is owed from the "
                "hire: the earlier months are charged on the pay of this run, "
                "an extra month paid in them left out"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            capability="contractual_funds",
            blocks=False,
        ),
    )
