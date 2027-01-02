"""The cash replacement of live-in domestic workers' board and lodging."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.board.handlers import _handle_board_lodging
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BoardLodgingEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_DAY = date(2026, 3, 10)
_PAYMENT = date(2026, 3, 27)


def _context(*, live_in: bool) -> _EventHandlerCtx:
    """Use the monthly chain of a domestic worker with or without meals in kind.

    Returns:
        The event context for the domestic agreement.
    """
    run = build_context(
        PeriodCalculationRequest(
            ccnl_id="lavoro-domestico-convivente"
            if live_in
            else "lavoro-domestico-non-convivente",
            level_code="BS",
            employer=EmployerProfile(headcount=Headcount(1)),
            period_id=PeriodId(2026, 3),
            payment_date=_PAYMENT,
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
    return replace(ctx, evt_id="board_away", hourly=hourly_terms(run))


def test_cash_value_of_three_days_without_board_is_not_a_second_tfr_accrual() -> None:
    """Art. 36 and Table F: 3 x (2.33 + 2.33 + 2.00) = €19.98 in cash."""
    ctx = _context(live_in=True)
    effect = _handle_board_lodging(BoardLodgingEvent(_DAY, 3), ctx)
    paid = Decimal("19.98")
    (item,) = effect.items
    assert isinstance(item, FixedAllowanceEarning)
    assert (item.quantity, item.amount, item.item_id) == (
        Decimal(3),
        paid,
        "board_away",
    )
    assert (item.competence_period, item.payment_date) == (ctx.cp, _PAYMENT)
    (posting,) = effect.intents
    assert (posting.entry_id, posting.source_item_id) == (
        "cash_board_away",
        "board_away",
    )
    assert posting.pay_item_kind == "fixed_allowance_earning"
    assert posting.account is AccountKind.CASH_EARNINGS
    assert posting.amount == paid
    assert posting.policy_decision_id is not None
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        paid,
        paid,
        Decimal(0),
    )
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "board_lodging_substitute"
    assert decision.rule == f"{ctx.hourly.ruleset}:board_lodging"
    assert decision.rule_version == ctx.hourly.version
    assert decision.capability == "board_lodging"
    assert decision.amount == paid
    assert decision.inputs == {
        "days": Decimal(3),
        "monthly_in_kind": Decimal("199.80"),
        "daily_value": Decimal("6.66"),
    }


def test_non_live_in_worker_has_no_board_to_replace() -> None:
    """Art. 36: a cash replacement is only due for a benefit provided in kind."""
    ctx = _context(live_in=False)
    with pytest.raises(
        InvalidInputError,
        match="the pay of the worker provides no board and lodging in kind",
    ) as caught:
        _handle_board_lodging(BoardLodgingEvent(_DAY, 3), ctx)
    assert caught.value.field == "BoardLodgingEvent"
    assert caught.value.feature == "board_lodging"
