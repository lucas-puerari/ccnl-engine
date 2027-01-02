"""Apply leave events to the accrual balances of a run."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.accrual.ferie.rules import leave_year
from italian_payroll_engine.leave.hours.services import (
    day_ratio,
    taken_difference,
    taken_parts,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.leave.handlers import LeaveTerms
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.leave.settlement.models import (
        LeaveSettlement,
    )
    from italian_payroll_engine.period.context.services import RunContext

from italian_payroll_engine.leave.settlement.valuation.services import _settlement_terms


def _leave_period(
    rules: LeaveRules | None, event: LeaveTakenEvent
) -> tuple[int, int | None]:
    """Find the balance an event is taken from.

    Returns:
        The leave year, and the month of the event for a bank whose hours are
        paid a number of months after they were worked.
    """
    day = event.event_date
    bank = None if rules is None else rules.banked_overtime
    if (
        bank is not None
        and bank.payout_after_months is not None
        and event.bucket is bank.bucket
    ):
        return day.year, day.month
    return leave_year(rules, day), None


def _event_parts(
    ctx: RunContext, rules: LeaveRules | None, event: LeaveTakenEvent
) -> tuple[tuple[Decimal, Decimal], ...]:
    """Split a leave event at the changes of working time.

    Returns:
        Its quantities and the part-time ratio of each, in date order.
    """
    request = ctx.request
    if not hours_changes(request):
        return ((event.quantity, day_ratio(request, event.event_date)),)
    agreed = None
    if rules is not None and event.bucket is LeaveBucket.FERIE:
        agreed = rules.ferie_week_days
    return taken_parts(
        request,
        event,
        week_days=agreed or request.full_time_week_days or 5,
        holidays=ctx.repo.load_national_holidays().in_year(ctx.cp.year),
    )


def _check_donation(events: Iterable[object], rules: LeaveRules | None) -> None:
    """Reconcile all donated days taken in the run against the annual grant.

    Raises:
        InvalidInputError: When the agreement or annual statement does not
            support the use of these donated days.
    """
    donated = tuple(
        (event.donation, event.quantity)
        for event in events
        if isinstance(event, LeaveTakenEvent) and event.donation is not None
    )
    if not donated:
        return
    field = "LeaveTakenEvent.donation"
    cap = None if rules is None else rules.donated_ferie_annual_cap
    if cap is None:
        msg = "the agreement has no donated ferie rule"
        raise InvalidInputError(msg, field=field, feature="leave")
    statement = donated[0][0]
    if any(other != statement for other, _ in donated):
        msg = "use the same annual donation statement for all spells in the run"
        raise InvalidInputError(msg, field=field, feature="leave")
    statement.check_usage(
        sum((days for _, days in donated), Decimal(0)), annual_limit=cap
    )


def _taken(
    ctx: RunContext, account: LeaveAccount, terms: LeaveTerms
) -> tuple[LeaveAccount, LeaveSettlement | None]:
    """Take the leave of the run from the account.

    Returns:
        The account after it, and the difference of days matured at other hours.
    """
    events = ctx.request.events
    _check_donation(events, terms.rules)
    after = [(account, Decimal(1))]
    in_days = False
    for event in events:
        if not isinstance(event, LeaveTakenEvent) or event.donation is not None:
            continue
        if not terms.counts(event.bucket):
            continue
        in_days = in_days or event.bucket.unit == "days"
        year, month = _leave_period(terms.rules, event)
        for quantity, ratio in _event_parts(ctx, terms.rules, event):
            account = account.taken(event.bucket, year, quantity, accrual_month=month)
            after.append((account, ratio))
    if not in_days:
        return account, None
    now = _settlement_terms(ctx, terms)
    return account, taken_difference(tuple(after), now, terms.period_hours)
