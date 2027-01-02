"""Pay of the standby at a share of the normal hour or of the month."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.standby.inputs import StandbyKind

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.standby.inputs import StandbyEvent
    from italian_payroll_engine.working_time.standby.share.models import (
        StandbyHourShares,
    )

__all__ = ["call_rate", "share_pay"]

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

#: The days whose calls a CCNL pays by the hour: of a holiday, or not.
_CALL_DAYS = {
    StandbyKind.HOURS: False,
    StandbyKind.WORKED_DAY: False,
    StandbyKind.REST_DAY: False,
    StandbyKind.HOLIDAY: True,
}


def call_rate(
    event: StandbyEvent, shares: StandbyHourShares | None, hourly: HourlyTerms
) -> Decimal:
    """Return what each call of the event is paid by the normal hour.

    Returns:
        The share of the day times the normal hour; zero without calls or for
        a CCNL that pays no share.

    Raises:
        MissingRuleError: When the event is a week, whose days differ.
    """
    if shares is None or not event.calls:
        return Decimal(0)
    holiday = _CALL_DAYS.get(event.kind)
    if holiday is None:
        msg = "the CCNL pays a call by the day it falls on, and the event is a week"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=hourly.ruleset,
            remediation="state the days with calls as standby events of a day",
        )
    series = shares.holiday if holiday else shares.workday
    with rule_scope(ruleset=hourly.ruleset, feature=_FEATURE):
        share = series.value_at(event.event_date)
    return share * hourly.base(event.event_date, "StandbyEvent.calls", _FEATURE).rate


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
