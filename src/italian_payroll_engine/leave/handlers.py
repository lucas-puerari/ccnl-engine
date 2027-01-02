"""Handler of the paid leave taken in a period.

The leave is paid at the normal rate: the monthly pay of the period already
holds the time off, so the handler posts nothing.  It decides the ``leave``
capability: final when the CCNL accrues the bucket the leave is taken from,
incomplete otherwise, since its balance (and the indemnity of the residual
at the end of the employment) cannot be kept.  The balance itself is
consumed by :func:`~italian_payroll_engine.leave.services.run_leave`.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

if TYPE_CHECKING:
    from italian_payroll_engine.leave.hours.models import PeriodHours
    from italian_payroll_engine.leave.inputs import LeaveTakenEvent
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.leave.types import LeaveBucket

__all__ = ["LEAVE", "LeaveTerms", "_handle_leave_taken"]

#: Capability of the leave taken.
LEAVE = "leave"
#: Reason of leave taken from a bucket the CCNL accrues.
PAID_IN_MONTHLY_PAY = "paid_in_monthly_pay"
#: Reason of leave taken from a bucket the CCNL does not accrue.
BUCKET_NOT_MODELLED = "leave_bucket_not_modelled"


@dataclass(frozen=True)
class LeaveTerms:
    """The leave rules of the CCNL of a run.

    Attributes:
        rules: Leave rules of the CCNL, ``None`` when it has none.
        ruleset: Ruleset identifier of the CCNL.
        version: Ruleset version.
        part_time_ratio: Weekly over full-time hours of a part-time worker,
            ``None`` for a full-time one or when either is not stated.
        by_event: Buckets of days a clause grants for an event, paid as such
            and without a balance: the leaves of arts. 138-140 of the
            Pubblici esercizi for the staff paid by the service percentage,
            whose pay does not hold them (art. 141).
        with_hours: Whether the ferie and the permits are paid with each hour
            worked, so none is left at the end (Studi art. 58, FISM annex 4).
        vertical: Whether the part time is vertical or mixed (``work_pattern``).
    """

    rules: LeaveRules | None
    ruleset: str
    version: str
    part_time_ratio: Decimal | None = None
    by_event: frozenset[LeaveBucket] = frozenset()
    with_hours: bool = False
    vertical: bool = False

    @property
    def period_hours(self) -> PeriodHours | None:
        """The clause that pays the ferie at the hours they matured at."""
        return None if self.rules is None else self.rules.period_hours

    def counts(self, bucket: LeaveBucket) -> bool:
        """Return whether the leave taken from ``bucket`` has a balance.

        Returns:
            ``False`` for a bucket of :attr:`by_event`.
        """
        return bucket not in self.by_event


def _handle_leave_taken(event: LeaveTakenEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Decide the leave taken: no pay of its own, a balance consumed.

    Returns:
        Handler result with the ``leave`` decision only.

    """
    terms = ctx.leave
    rules = None if terms is None else terms.rules
    _check_minimum_taken(event, rules)
    modelled = _bucket_modelled(event, terms)
    provenance = None if rules is None else rules.provenance
    decision = CalculationDecision(
        capability=LEAVE,
        status=CalculationStatus.FINAL if modelled else CalculationStatus.INCOMPLETE,
        reason_code=PAID_IN_MONTHLY_PAY if modelled else BUCKET_NOT_MODELLED,
        rule=(
            "work_rules.leave_rules"
            if terms is None
            else f"{terms.ruleset}:work_rules.leave_rules"
        ),
        rule_version="unknown" if terms is None else terms.version,
        inputs={
            "bucket": str(event.bucket),
            "quantity": event.quantity,
            "unit": event.bucket.unit,
        },
        source=None if provenance is None else provenance.location,
        amount=Decimal(0),
    )
    return EventEffect(decisions=[decision])


def _check_minimum_taken(event: LeaveTakenEvent, rules: LeaveRules | None) -> None:
    """Reject a permit request below its bucket's minimum.

    Raises:
        InvalidInputError: When the requested fraction is below the minimum.
    """
    if rules is None:
        return
    for permit in rules.permits:
        if (
            event.bucket is permit.bucket
            and permit.minimum_taken_hours is not None
            and event.quantity < permit.minimum_taken_hours
        ):
            msg = f"{event.bucket} needs {permit.minimum_taken_hours} hours"
            raise InvalidInputError(
                msg, field="LeaveTakenEvent.quantity", feature="leave"
            )


def _bucket_modelled(event: LeaveTakenEvent, terms: LeaveTerms | None) -> bool:
    """Return whether the requested bucket has a balance or an event grant.

    Returns:
        True for a bucket accrued by the CCNL or granted by the event.
    """
    if terms is None:
        return False
    return (terms.rules is not None and event.bucket in terms.rules.buckets) or (
        not terms.counts(event.bucket)
    )
