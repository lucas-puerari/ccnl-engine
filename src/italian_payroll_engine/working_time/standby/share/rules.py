"""Pay of the hours of standby at a share of the normal hour."""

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


def share_pay(
    event: StandbyEvent, shares: StandbyHourShares, hourly: HourlyTerms
) -> tuple[Decimal, Decimal]:
    """Return the hourly rate of a standby and its pay.

    Returns:
        The share of the normal hour and the rounded pay of the hours.

    Raises:
        MissingRuleError: When the event counts days or calls, which the
            CCNL pays through its hours and the work done.
    """
    series = {
        StandbyKind.HOURS: shares.workday,
        StandbyKind.HOLIDAY_HOURS: shares.holiday,
    }.get(event.kind)
    if series is None or event.calls:
        msg = "the CCNL pays standby by the hour, and no fee for a call"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=hourly.ruleset,
            remediation="state hours, and the work of a call as a SeparateWorkEvent",
        )
    with rule_scope(ruleset=hourly.ruleset, feature=_FEATURE):
        share = series.value_at(event.event_date)
    rate = share * hourly.base(event.event_date, "StandbyEvent.kind", _FEATURE).rate
    return rate, money(rate * event.quantity)
