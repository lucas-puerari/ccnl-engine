"""The overtime held by the agreed pay of the trips."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.trip.rules import trip_overtime

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

_FLAT = Decimal("350.20")
_DAYS = TravelAllowanceEvent(
    date(2026, 6, 15), 10, True, "none", daily_amount=Decimal("35.02")
)


def _terms(ccnl_id: str) -> TravelTerms:
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    return TravelTerms(work.travel_allowance, ccnl_id, legacy=False)


@pytest.mark.parametrize(
    ("pay", "overtime"),
    [("600.00", "249.80"), ("350.21", "0.01"), ("350.20", "0"), ("300.00", "0")],
)
def test_the_pay_above_the_flat_trasferta(pay: str, overtime: str) -> None:
    """Never below zero."""
    event = replace(_DAYS, trip_pay=Decimal(pay))
    terms = _terms("logistica-trasporto-confetra-viaggiante")
    assert trip_overtime(event, terms, _FLAT) == Decimal(overtime)


def test_days_without_an_agreed_pay() -> None:
    """Nothing is read, not even the CCNL."""
    assert trip_overtime(_DAYS, None, _FLAT) == Decimal(0)


@pytest.mark.parametrize("ccnl_id", [None, "logistica-trasporto-confetra"])
def test_a_ccnl_without_the_rule_refuses_it(ccnl_id: str | None) -> None:
    """The refusal says to state the two parts apart."""
    event = replace(_DAYS, trip_pay=Decimal(600))
    terms = None if ccnl_id is None else _terms(ccnl_id)
    with pytest.raises(MissingRuleError, match="no sourced rule on the pay by") as e:
        trip_overtime(event, terms, _FLAT)
    assert (e.value.feature, e.value.as_of) == ("travel_allowance", date(2026, 6, 15))
    assert e.value.remediation == "State the overtime and the trasferta apart."


def test_the_agreed_pay_needs_the_flat_trasferta() -> None:
    """The guidelines keep the two apart."""
    with pytest.raises(InvalidInputError, match="needs the flat trasferta") as e:
        replace(_DAYS, daily_amount=None, trip_pay=Decimal(600))
    assert e.value.field == "TravelAllowanceEvent.daily_amount"
    assert e.value.feature == "travel_allowance"
    with pytest.raises(InvalidInputError, match="trip_pay"):
        replace(_DAYS, trip_pay=Decimal(0))


def test_a_missing_fact_of_the_employer_names_the_day_of_the_event() -> None:
    """A CCNL with a legacy section needs to know whether the employer is one."""
    rules = cast("CcnlTravelAllowance", SimpleNamespace(legacy_section=object()))
    event = replace(_DAYS, trip_pay=Decimal(600))

    with pytest.raises(MissingRuleError) as error:
        trip_overtime(event, TravelTerms(rules, "x"), _FLAT)

    assert error.value.as_of == date(2026, 6, 15)
