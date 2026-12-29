"""The travel of a standby call and the managers without standby pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.standby.inputs import StandbyEvent
    from italian_payroll_engine.working_time.standby.models import StandbyRules

__all__ = [
    "MANAGER_UNKNOWN",
    "TRAVEL_UNKNOWN",
    "reject_manager",
    "standby_issues",
    "travel_pay",
]

#: A call has no stated travel time, which the CCNL pays.
TRAVEL_UNKNOWN = "standby_travel_hours_unknown"
#: The worker may be a manager without standby pay.
MANAGER_UNKNOWN = "standby_manager_unknown"

_FEATURE = "standby"
_ZERO = Decimal(0)


def reject_manager(
    event: StandbyEvent, rules: StandbyRules, hourly: HourlyTerms
) -> None:
    """Reject the standby of a manager the CCNL leaves out.

    Raises:
        MissingRuleError: When the worker holds the role.
    """
    managers = rules.managers
    if managers is None or managers.role not in (hourly.roles or ()):
        return
    msg = f"the CCNL leaves the role {managers.role!r} out of the standby pay"
    raise MissingRuleError(
        msg,
        as_of=event.event_date,
        feature=_FEATURE,
        ruleset=hourly.ruleset,
        remediation="pay what the employer agreed with the worker as a bonus",
    )


def travel_pay(
    event: StandbyEvent, rules: StandbyRules, hourly: HourlyTerms
) -> Decimal:
    """Return the pay of the travel of the calls.

    Returns:
        The hours of travel times the share of the hourly base, rounded to
        the cent; zero without hours of travel.

    Raises:
        MissingRuleError: When the CCNL has no rule for the hours stated.
    """
    if not event.travel_hours:
        return _ZERO
    if rules.travel_share is None:
        msg = "the CCNL sets no pay for the travel of a standby call"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=hourly.ruleset,
            remediation="state the hours with the event of the work they count as",
        )
    base = hourly.base(event.event_date, "StandbyEvent.travel_hours", _FEATURE)
    return money(event.travel_hours * rules.travel_share * base.rate)


def standby_issues(
    event: StandbyEvent, rules: StandbyRules, hourly: HourlyTerms
) -> list[CalculationIssue]:
    """Return the missing facts of the standby of a run.

    Returns:
        One issue for calls without their hours of travel, one for a level
        that may be of a manager without standby pay when the roles are not
        stated.
    """
    issues = []
    if rules.travel_share is not None and event.calls and event.travel_hours is None:
        message = (
            f"the standby of {event.event_date} has {event.calls} calls and no "
            f"hours of travel, which the CCNL pays {rules.travel_share:.0%} of the "
            "hour: state StandbyEvent.travel_hours, 0 for interventions from remote"
        )
        issues.append(_missing(TRAVEL_UNKNOWN, message, "travel_hours"))
    managers = rules.managers
    if (
        managers is not None
        and hourly.roles is None
        and hourly.level_code in managers.levels
    ):
        message = (
            f"the CCNL pays no standby to the role {managers.role!r}, which a "
            f"worker of level {hourly.level_code} may hold: state Employment.roles; "
            "the standby is paid meanwhile"
        )
        issues.append(
            _missing(MANAGER_UNKNOWN, message, "roles", blocks=managers.identified)
        )
    return issues


def _missing(
    code: str, message: str, fact: str, *, blocks: bool = True
) -> CalculationIssue:
    return CalculationIssue(
        code,
        message,
        CalculationStatus.PROVISIONAL,
        fact=fact,
        capability=_FEATURE,
        blocks=blocks,
    )
