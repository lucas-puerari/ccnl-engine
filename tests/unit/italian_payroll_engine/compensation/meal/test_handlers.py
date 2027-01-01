"""An owed meal not served is valued in cash at the domestic-worker tariff."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.meal.handlers import _handle_meal_indennity
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import MealIndennityEvent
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

_DOMESTIC = "lavoro-domestico-non-convivente"
_PAYMENT = date(2026, 1, 27)


def _context(slug: str, level: str, day: date) -> _EventHandlerCtx:
    """Use the event month and January 2026 payment rules.

    Returns:
        The event context for a worker using the chosen agreement.
    """
    run = build_context(
        PeriodCalculationRequest(
            ccnl_id=slug,
            level_code=level,
            period_id=PeriodId(day.year, day.month),
            payment_date=_PAYMENT,
            employer=EmployerProfile(headcount=Headcount(1)),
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
    return replace(ctx, evt_id="meal_1", hourly=hourly_terms(run))


@pytest.mark.parametrize("day", [date(2026, 1, 1), date(2026, 1, 2)])
def test_cash_substitute_uses_the_2026_lunch_value(day: date) -> None:
    """Domestic art. 14 c. 8 and Table F: five unserved meals at €2.33 pay €11.65."""
    ctx = _context(_DOMESTIC, "BS", day)
    effect = _handle_meal_indennity(MealIndennityEvent(day, 5), ctx)
    pay = Decimal("11.65")
    (item,) = effect.items
    assert isinstance(item, FixedAllowanceEarning)
    assert (item.quantity, item.amount, item.item_id) == (Decimal(5), pay, "meal_1")
    assert (item.competence_period, item.payment_date) == (ctx.cp, _PAYMENT)
    (posting,) = effect.intents
    assert (posting.entry_id, posting.source_item_id, posting.pay_item_kind) == (
        "cash_meal_1",
        "meal_1",
        "fixed_allowance_earning",
    )
    assert (posting.account, posting.amount) == (AccountKind.CASH_EARNINGS, pay)
    assert posting.policy_decision_id is not None
    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == (
        pay,
        pay,
        Decimal(0),
    )
    (decision,) = effect.decisions
    assert (decision.capability, decision.reason_code) == (
        "meal_indennity",
        "meal_indennity_paid",
    )
    assert (decision.rule, decision.rule_version) == (
        f"{ctx.hourly.ruleset}:meal_indennity",
        ctx.hourly.version,
    )
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == pay
    assert decision.inputs == {"days": Decimal(5), "daily_value": Decimal("2.33")}


def test_a_missing_daily_meal_rate_names_the_day() -> None:
    """Commercio has no such tariff; the refusal names the date of the meal."""
    day = date(2026, 1, 2)
    ctx = _context("commercio-confcommercio", "4", day)
    with pytest.raises(
        InvalidInputError, match=rf"no valore convenzionale of the meal on {day}"
    ) as caught:
        _handle_meal_indennity(MealIndennityEvent(day, 1), ctx)
    assert caught.value.field == "MealIndennityEvent"
    assert caught.value.feature == "meal_indennity"
