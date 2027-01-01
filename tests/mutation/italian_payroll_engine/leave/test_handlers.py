"""The leave taken decides ``leave``: no pay of its own, a balance consumed."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.handlers import LeaveTerms, _handle_leave_taken
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_EVENT = LeaveTakenEvent(date(2026, 7, 6), LeaveBucket.FERIE, Decimal(10))


def _ctx(terms: LeaveTerms | None) -> _EventHandlerCtx:
    return cast("_EventHandlerCtx", SimpleNamespace(leave=terms))


def test_leave_of_an_accrued_bucket_is_final_and_pays_nothing() -> None:
    """Ferie of a CCNL that accrues them: final, amount zero, no posting."""
    rules = LeaveRules(default_annual_days=Decimal(26), ferie_accrual=FerieAccrual())
    effect = _handle_leave_taken(_EVENT, _ctx(LeaveTerms(rules, "ccnl/x", "1")))

    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "paid_in_monthly_pay",
        Decimal(0),
    )
    assert decision.rule == "ccnl/x:work_rules.leave_rules"
    assert effect.intents == []


def test_the_decision_cites_the_ccnl_leave_rules() -> None:
    """Commercio: its ruleset, its version, the clause and the leave taken."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    rules = work.leave_rules
    assert rules is not None
    assert rules.provenance is not None
    effect = _handle_leave_taken(_EVENT, _ctx(LeaveTerms(rules, "ccnl/c", "2")))

    (decision,) = effect.decisions
    assert (decision.rule, decision.rule_version, decision.source) == (
        "ccnl/c:work_rules.leave_rules",
        "2",
        rules.provenance.location,
    )
    assert decision.inputs == {
        "bucket": "ferie",
        "quantity": Decimal(10),
        "unit": "days",
    }


@pytest.mark.parametrize("hours", ["1.99", "2"])
def test_permit_minimum_is_inclusive(hours: str) -> None:
    """The two-hour minimum accepts equality, not one hundredth below it."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(40)),),
        minimum_taken_hours=Decimal(2),
    )
    terms = LeaveTerms(
        LeaveRules(default_annual_days=Decimal(20), permits=(permit,)), "ccnl/x", "1"
    )
    event = LeaveTakenEvent(_EVENT.event_date, LeaveBucket.ROL, Decimal(hours))
    if hours == "1.99":
        with pytest.raises(InvalidInputError) as caught:
            _handle_leave_taken(event, _ctx(terms))
        assert caught.value.field == "LeaveTakenEvent.quantity"
        assert caught.value.feature == "leave"
    else:
        (decision,) = _handle_leave_taken(event, _ctx(terms)).decisions
        assert decision.status is CalculationStatus.FINAL
        assert decision.amount == 0


def test_leave_without_rules_is_incomplete() -> None:
    """No leave rules in the context: the bucket is not modelled."""
    effect = _handle_leave_taken(_EVENT, _ctx(None))

    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.rule_version) == (
        CalculationStatus.INCOMPLETE,
        "leave_bucket_not_modelled",
        "unknown",
    )
    assert (decision.rule, decision.source) == ("work_rules.leave_rules", None)
