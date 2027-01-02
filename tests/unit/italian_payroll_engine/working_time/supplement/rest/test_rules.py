"""AIOP/ARIS Art. 31: holiday hours left without rest are paid at the hour."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.rest.rules import holiday_rest_pay

_DUE = date(2026, 8, 6)
_EVENT = HolidayWorkEvent(_DUE, unrested_hours=Decimal(4))
_RULE = "ccnl:work_rules.time_supplements.holiday_rest_settlement"


def test_the_decision_shows_the_hours_the_base_and_the_clause() -> None:
    """4 hours at 1560 / 156 = 10 an hour are 40.00, in the TFR as unread."""
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    chain = MonthlyPayChain(Decimal(1560), Decimal(0), ())
    terms = HourlyTerms(ccnl=ccnl, chain=chain)
    result = holiday_rest_pay(_EVENT, Decimal(4), terms)
    assert terms.supplements is not None
    clause = terms.supplements.holiday_rest_settlement
    assert clause is not None
    assert result.decisions == (
        CalculationDecision(
            capability="holiday_work",
            status=CalculationStatus.FINAL,
            reason_code="holiday_rest_settlement",
            rule=_RULE,
            rule_version="none",
            inputs={
                "unrested_hours": Decimal(4),
                "hourly_base_method": "gross_incl_allowances",
                "hourly_base[base_salary]": Decimal(1560),
                "hourly_base[seniority]": Decimal(0),
                "hourly_base_monthly": Decimal(1560),
                "hourly_divisor": Decimal(156),
                "hourly_base_rate": Decimal(10),
                "individual_elements": "none",
            },
            source=clause.location,
            amount=Decimal("40.00"),
        ),
    )
    assert result.event.hours == Decimal(4)
    assert (result.tfr.included, result.tfr.not_read) == (Decimal(0), Decimal("40.00"))
    assert result.ordinary_tax


def test_without_the_clause_the_hours_field_is_named() -> None:
    """The caller is told to leave the settlement event out."""
    with pytest.raises(MissingRuleError) as error:
        holiday_rest_pay(_EVENT, Decimal(4), HourlyTerms())
    assert (error.value.feature, error.value.as_of) == ("holiday_work", _DUE)
    assert (
        ": the CCNL has no holiday rest settlement, and "
        "HolidayWorkEvent.unrested_hours "
    ) in str(error.value)
    assert error.value.remediation is not None
    assert error.value.remediation.endswith(" omit the settlement event")


def test_stated_unrested_hours_cannot_replace_the_missing_hourly_base() -> None:
    """The clause prices four stated hours, but no verified rate is available."""
    terms = HourlyTerms(ccnl=load_ccnl("sanita-privata-aiop-aris"))
    with pytest.raises(MissingRuleError) as error:
        holiday_rest_pay(_EVENT, Decimal(4), terms)
    assert (error.value.feature, error.value.as_of) == ("holiday_work", _DUE)
    assert str(error.value).endswith(": the CCNL (ccnl) has no verified hourly base")
    assert error.value.remediation is None
