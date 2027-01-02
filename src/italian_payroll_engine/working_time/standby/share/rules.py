"""Pay of the standby at a share of the normal hour or of the month."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.standby.inputs import StandbyKind

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.standby.inputs import StandbyEvent
    from italian_payroll_engine.working_time.standby.share.models import (
        StandbyHourShares,
    )

__all__ = ["share_pay"]

_FEATURE = "standby"
#: What the caller is told of a unit without a share: message and remediation.
_HOURS_ONLY = (
    "the CCNL pays standby by the hour, and no fee for a call",
    "state hours, and the work of a call as a SeparateWorkEvent",
)
_HOURS_OR_MONTH = (
    "standby is paid by the hour or the month, without the fee of a call",
    "state hours or a month, and the fee of a call as a BonusEvent",
)


def share_pay(
    event: StandbyEvent, shares: StandbyHourShares, hourly: HourlyTerms
) -> tuple[Decimal, Decimal]:
    """Return the rate of a unit of standby and its pay.

    Returns:
        The share of the normal hour, or of the monthly pay at the hours of
        the worker, and the rounded pay of the units.

    Raises:
        MissingRuleError: When the event counts days or calls, which the
            CCNL pays through its hours and the work done.
    """
    series = {
        StandbyKind.HOURS: shares.workday,
        StandbyKind.HOLIDAY_HOURS: shares.holiday,
        StandbyKind.MONTH: shares.month,
    }.get(event.kind)
    if series is None or event.calls:
        msg, remediation = _HOURS_ONLY if shares.month is None else _HOURS_OR_MONTH
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=hourly.ruleset,
            remediation=remediation,
        )
    with rule_scope(ruleset=hourly.ruleset, feature=_FEATURE):
        share = series.value_at(event.event_date)
    base = hourly.base(event.event_date, "StandbyEvent.kind", _FEATURE)
    month = event.kind is StandbyKind.MONTH
    rate = share * (base.monthly * hourly.day_share if month else base.rate)
    return rate, money(rate * event.quantity)
