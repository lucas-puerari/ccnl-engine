"""The decision of an absence deducted at the CCNL quota, and what it cites."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.policies import RULE_PATH, stated_rules
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.working_time.hourly.policies import BASE_PATH

if TYPE_CHECKING:
    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.policies import AbsenceQuota
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "ABSENCE_QUOTA_APPLIED",
    "HOURS_LEFT_OUT",
    "absence_decision",
    "left_out_decision",
]

#: Reason of the decision of an absence deducted at the CCNL quota.
ABSENCE_QUOTA_APPLIED = "ccnl_absence_quota_applied"
#: Reason of the decision of an absence whose hours a pay by the hour leaves out.
HOURS_LEFT_OUT = "absent_hours_left_out_of_the_hours_paid"
#: Path of the pay an absence divides, when its clause names it.
_OWN_BASE = f"{RULE_PATH}.base_excluded"
_FEATURE = "absence"


def _rule_cited(
    quota: AbsenceQuota, terms: HourlyTerms
) -> tuple[str, SourceLocation | None]:
    """Return the path of the rule a deduction cites and its source.

    Returns:
        The clause read on the hours, when the file has one and the hours
        deduct; the rule of the hourly base for hours under a daily rule taken
        by analogy; else the absence rule.
    """
    if quota.day_clause is not None:
        return f"{RULE_PATH}.unpaid_day", quota.day_clause[0].provenance.location
    rules = stated_rules(terms)
    if rules is None:
        return RULE_PATH, None
    if quota.declared_reading and rules.declared_day_provenance is not None:
        return (
            f"{RULE_PATH}.declared_day_provenance",
            rules.declared_day_provenance.location,
        )
    by_hour = not quota.declared_reading and quota.divisor == quota.base.divisor
    if by_hour and rules.hours is not None:
        return f"{RULE_PATH}.hours", rules.hours.provenance.location
    if quota.method is not rules.daily_divisor_method:
        return BASE_PATH, terms.base_source
    record = rules.provenance
    return RULE_PATH, None if record is None else record.location


def absence_decision(
    quota: AbsenceQuota, terms: HourlyTerms, gross: Decimal
) -> CalculationDecision:
    """Return the decision of an absence deducted at the CCNL quota.

    Args:
        quota: The deduction.
        terms: The hourly terms of the run.
        gross: Amount the event posts, negative.

    Returns:
        An ``absence`` decision citing the CCNL absence rule.
    """
    rules = stated_rules(terms)
    path, source = _rule_cited(quota, terms)
    own_base = rules is not None and rules.base_excluded is not None
    base_path = _OWN_BASE if own_base else BASE_PATH
    day_inputs: dict[str, Decimal | str] = {}
    if quota.day_clause is not None:
        clause, pay = quota.day_clause
        if clause.base_excluded is not None:
            base_path = f"{path}.base_excluded"
        day_inputs = {
            "unpaid_day_method": clause.method.value,
            "unpaid_day_pay": pay,
            "unpaid_day_multiplier": clause.multiplier,
        }
    if quota.declared_reading:
        day_inputs = {
            "declared_daily_base": quota.base.monthly,
            **{f"daily_base[{code}]": value for code, value in quota.base.components},
        }
    else:
        day_inputs.update(quota.base.inputs())
        day_inputs["hourly_base_rule"] = terms.rule_of(base_path)
    return CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=ABSENCE_QUOTA_APPLIED,
        rule=terms.rule_of(path),
        rule_version=terms.version,
        inputs={
            "daily_divisor_method": quota.method.value,
            "quota_divisor": quota.divisor,
            "units": quota.units,
            **({} if quota.held_to is None else {"held_to_days": quota.held_to}),
            **day_inputs,
        },
        source=source,
        amount=gross,
    )


def left_out_decision(event: AbsenceEvent, terms: HourlyTerms) -> CalculationDecision:
    """Return the decision of an absence of a worker paid the hours of the month.

    Returns:
        An ``absence`` decision at zero: the hours of the absence are not among
        those the run pays.
    """
    return CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=HOURS_LEFT_OUT,
        rule=terms.rule_of("parameters.hourly_pay"),
        rule_version=terms.version,
        inputs={"hours": event.hours},
        amount=Decimal(0),
    )
