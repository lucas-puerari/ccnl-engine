"""Payment of holiday hours left without rest past the contractual deadline."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.hourly.validators import reject_underived
from italian_payroll_engine.working_time.results import WorkResolution
from italian_payroll_engine.working_time.tfr.rules import tfr_share

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.inputs import HolidayWorkEvent

_FIELD = "HolidayWorkEvent.unrested_hours"
_FEATURE = "holiday_work"
_RULE = "work_rules.time_supplements.holiday_rest_settlement"


def holiday_rest_rule(terms: HourlyTerms) -> tuple[str, RuleProvenance | None]:
    """Return the source record of the cash settlement clause.

    Returns:
        The rule identifier and provenance, if the agreement sets the rule.
    """
    supplements = terms.supplements
    rule = None if supplements is None else supplements.holiday_rest_settlement
    return terms.rule_of(_RULE), rule


def holiday_rest_pay(
    event: HolidayWorkEvent, hours: Decimal, terms: HourlyTerms
) -> WorkResolution:
    """Use the contractual hourly quota, not the premium of the old shift.

    Returns:
        The separate settlement of the hours and the decision that priced it.
    """
    rule_id, rule = holiday_rest_rule(terms)
    day = event.event_date
    if rule is None:
        reject_underived(
            _FIELD,
            _FEATURE,
            day,
            "the CCNL has no holiday rest settlement",
            "omit the settlement event",
        )
    base = terms.base(day, None, _FEATURE)
    amount = money(hours * base.rate)
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="holiday_rest_settlement",
        rule=rule_id,
        rule_version=terms.version,
        inputs={"unrested_hours": hours, **base.inputs()},
        source=rule.location,
        amount=amount,
    )
    paid = replace(event, unrested_hours=None, supplement_amount=amount, hours=hours)
    return WorkResolution(
        paid,
        (decision,),
        tfr=tfr_share(terms.ccnl, event, amount, None, hour=amount),
        ordinary_tax=True,
    )
