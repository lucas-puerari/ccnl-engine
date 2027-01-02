"""Electoral duty: one daily quota per day, unless the worker takes rest."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.polling_duty.handlers import (
    _handle_polling_duty,
)
from italian_payroll_engine.compensation.polling_duty.rules import polling_duty_terms
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import PollingDutyEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.models import OneOffEarning
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_PAYMENT = date(2026, 3, 27)
_DAYS = (date(2026, 3, 21), date(2026, 3, 22))
_ISO_DAYS = "2026-03-21,2026-03-22"


@pytest.fixture
def context() -> _EventHandlerCtx:
    """Use a level 4 shop worker with the national third element.

    Returns:
        The event context with the daily quota for the worker.
    """
    run = build_context(
        PeriodCalculationRequest(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            period_id=PeriodId(2026, 3),
            payment_date=_PAYMENT,
            employer=EmployerProfile(
                headcount=Headcount(20), provincial_pay_element=False
            ),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    var_pay = run.var_pay_rules
    ctx = event_context(
        run.cp,
        _PAYMENT,
        run.resolver,
        run.policy_context,
        fringe_threshold_of(
            var_pay.fringe_benefit, var_pay.year, with_children=False, missing_fact=None
        ),
    )
    return replace(ctx, evt_id="march_election", polling_duty=polling_duty_terms(run))


def test_two_polling_days_are_a_single_cash_posting_with_all_bases(
    context: _EventHandlerCtx,
) -> None:
    """L. 69/1992 art. 1 and Commercio art. 214: 2 x €1783.75 / 26 rounds to €137.21."""
    effect = _handle_polling_duty(
        PollingDutyEvent(_DAYS, compensatory_rest=False), context
    )
    amount = Decimal("137.21")
    (earning,) = effect.items
    assert isinstance(earning, OneOffEarning)
    assert (earning.quantity, earning.amount) == (Decimal(2), amount)
    assert earning.item_id == "march_election_polling_duty"
    assert (earning.competence_period, earning.payment_date) == (context.cp, _PAYMENT)
    assert _ISO_DAYS in (earning.source or "")
    (posting,) = effect.intents
    assert (posting.account, posting.amount) == (AccountKind.CASH_EARNINGS, amount)
    assert (posting.entry_id, posting.source_item_id) == (
        f"cash_{earning.item_id}",
        earning.item_id,
    )
    assert posting.pay_item_kind == "one_off_earning"
    assert posting.policy_decision_id == "it/earning/ordinary"
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (amount,) * 3
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "polling_duty_paid"
    assert decision.capability == "polling_duty"
    assert decision.rule == "law/polling-duty:l69-1992-art1"
    assert decision.rule_version == "2026"
    assert decision.amount == amount
    assert decision.inputs == {
        "days": _ISO_DAYS,
        "monthly": Decimal("1783.75"),
        "divisor": Decimal(26),
    }


@pytest.mark.parametrize("rest", [True, None], ids=["rest", "unstated"])
def test_only_an_explicit_rest_choice_finishes_without_payment(
    context: _EventHandlerCtx, rest: bool | None
) -> None:
    """L. 69/1992: rest is an alternative; an unstated choice blocks instead."""
    effect = _handle_polling_duty(
        PollingDutyEvent(_DAYS, compensatory_rest=rest), context
    )
    assert not effect.items
    assert not effect.intents
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        Decimal(0),
    ) * 3
    if rest:
        assert not effect.issues
        (decision,) = effect.decisions
        assert decision.reason_code == "polling_duty_compensatory_rest"
        assert decision.status is CalculationStatus.FINAL
        assert decision.amount == 0
        assert decision.inputs == {"days": _ISO_DAYS}
    else:
        assert not effect.decisions
        (issue,) = effect.issues
        assert issue.code == "polling_duty_rest_unstated"
        assert issue.fact == "compensatory_rest"
        assert issue.blocks
        assert issue.status is CalculationStatus.INCOMPLETE
        assert _ISO_DAYS in issue.message
        assert issue.message.endswith("nothing is paid")
