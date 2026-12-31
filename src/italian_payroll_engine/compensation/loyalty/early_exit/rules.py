"""Part of a once-only award paid when the employment ends before it.

Consorzi agrari art. 43 c. 2: "In caso di risoluzione del rapporto, non ai
sensi dell'art. 2119 codice civile, prima del compimento del venticinquesimo
anno, il lavoratore avrà diritto a due delle suddette mensilità, nel caso
sia iniziato il ventunesimo anno e all'intero importo delle tre mensilità,
nel caso sia iniziato il venticinquesimo anno."
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.loyalty.cause.rules import _missing
from italian_payroll_engine.compensation.loyalty.rules import (
    LoyaltySettlement,
    _award_amount,
)
from italian_payroll_engine.compensation.loyalty.termination.services import (
    _closes,
    _posted,
    _whole_years,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["early_exit_award"]

_JUST_CAUSE = frozenset({TerminationCause.DISMISSAL, TerminationCause.RESIGNATION})


def _excluded(period: EmploymentPeriod) -> bool | LoyaltySettlement:
    """Whether the employment ends by a just cause (art. 2119 c.c.).

    Returns:
        ``True`` or ``False``, or an incomplete settlement naming the fact
        that is not stated.
    """
    if period.ended_by is None:
        return _missing("ended_by")
    if period.ended_by not in _JUST_CAUSE:
        return False
    if period.just_cause is None:
        return _missing("just_cause")
    return period.just_cause


def early_exit_award(
    ctx: RunContext, clause: LoyaltyPremium, period: EmploymentPeriod
) -> LoyaltySettlement:
    """Pay the months of the award the years begun earn on an early end.

    Returns:
        The months of the highest year begun, on the run of the month the
        employment ends; an incomplete settlement naming a missing fact; or
        nothing before the first year or after the award's own threshold.
    """
    ended = period.ended_on
    if ended is None or not _closes(ctx, ended):
        return LoyaltySettlement()
    start = period.uninterrupted_service_started_on or period.started_on
    years = _whole_years(start, ended)
    begun = [y for y in clause.early_exit_months if years >= y - 1]
    full = _award_amount(ctx, clause, ended)
    if years >= clause.service_years or not begun or full is None:
        return LoyaltySettlement()
    excluded = _excluded(period)
    if isinstance(excluded, LoyaltySettlement):
        return excluded
    if excluded:
        return LoyaltySettlement()
    months = clause.early_exit_months[max(begun)]
    amount = money(full * months / clause.months)
    return _posted(
        ctx,
        clause,
        (amount, months),
        ended,
        ("loyalty_early_exit", {"whole_years": str(years), "months": str(months)}),
    )
