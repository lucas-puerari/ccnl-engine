"""The board handler records what to withhold, without a cash or tax posting."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.board.price.handlers import (
    _ccnl_price,
    _handle_board_taken,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BoardTakenEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_D = Decimal
_DAY = date(2026, 1, 15)
_TURISMO = "turismo-federalberghi"
_FIPE = "pubblici-esercizi-fipe-angem"


def _context(slug: str = _TURISMO) -> _EventHandlerCtx:
    """Set the event terms of a level-6 worker in the event month.

    Returns:
        The event context with the CCNL's rules and policy resolver.
    """
    payment = date(2026, 1, 28)
    request = PeriodCalculationRequest(
        ccnl_id=slug,
        level_code="6",
        period_id=PeriodId(2026, 1),
        payment_date=payment,
        employer=EmployerProfile(headcount=Headcount(20)),
    )
    run = build_context(request, bundled_repository(), bundled_policies())
    var_pay = run.var_pay_rules
    ctx = event_context(
        run.cp,
        payment,
        run.resolver,
        run.policy_context,
        fringe_threshold_of(
            var_pay.fringe_benefit, var_pay.year, with_children=False, missing_fact=None
        ),
    )
    return replace(ctx, hourly=hourly_terms(run))


@pytest.mark.parametrize(
    ("day", "price"),
    [
        (date(2025, 12, 31), "0.95"),
        (date(2026, 1, 1), "1.05"),
        (date(2026, 1, 2), "1.05"),
    ],
)
def test_federalberghi_meal_price_changes_at_the_start_of_2026(
    day: date, price: str
) -> None:
    """Allegato 1 lett. d sets €0.95 through December and €1.05 from January 1."""
    assert _ccnl_price(load_ccnl(_TURISMO), "meal", day) == _D(price)


def test_local_meal_price_replaces_only_its_own_category() -> None:
    """Local lunch costs €1.25; national breakfast and night stay €0.19/€1.17."""
    ctx = _context()
    result = _handle_board_taken(
        BoardTakenEvent(
            _DAY, meals=3, meal_price=_D("1.25"), breakfasts=2, overnights=5
        ),
        ctx,
    )
    (decision,) = result.decisions
    # 3 x 1.25 + 2 x 0.19 + 5 x 1.17 = 9.98, all from net pay only.
    assert decision.amount == _D("9.98")
    assert decision.reason_code == "board_price_withheld"
    assert decision.status is CalculationStatus.FINAL
    assert decision.capability == "board_price"
    assert decision.rule == f"{ctx.hourly.ruleset}:board_price"
    assert decision.rule_version == ctx.hourly.version
    assert decision.inputs == {
        "meals": _D(3),
        "meal_price": _D("1.25"),
        "breakfasts": _D(2),
        "breakfast_price": _D("0.19"),
        "overnights": _D(5),
        "overnight_price": _D("1.17"),
    }
    assert (result.inps_delta, result.irpef_delta, result.tfr_delta) == (_D(0),) * 3
    assert not result.items
    assert not result.intents
    assert not result.issues


@pytest.mark.parametrize(
    ("slug", "event", "field", "words"),
    [
        (_FIPE, BoardTakenEvent(_DAY, breakfasts=1), "breakfast_price", "breakfast"),
        (
            _TURISMO,
            BoardTakenEvent(_DAY, lodging_months=1),
            "lodging_month_price",
            "lodging month",
        ),
    ],
)
def test_missing_contractual_prices_name_the_field_to_supply(
    slug: str,
    event: BoardTakenEvent,
    field: str,
    words: str,
) -> None:
    """The agreement does not price all categories; ask for the matching unit price."""
    ctx = _context(slug)
    with pytest.raises(
        InvalidInputError, match=rf"sets no price of a {words} on 2026-01-15"
    ) as caught:
        _handle_board_taken(event, ctx)
    assert caught.value.field == f"BoardTakenEvent.{field}"
    assert caught.value.feature == "board_price"
    assert str(caught.value).endswith(f"state BoardTakenEvent.{field}")


@pytest.mark.parametrize(
    ("charged", "reason", "tfr"),
    [
        (None, None, "0"),
        (True, "board_price_withheld", "0"),
        (False, "board_value_in_tfr", "250.01"),
    ],
)
def test_live_in_charge_determines_where_the_local_value_goes(
    charged: bool | None,
    reason: str | None,
    tfr: str,
) -> None:
    """A local €250.005 value is withheld, in TFR, or unresolved, never taxable."""
    ctx = _context()
    event = BoardTakenEvent(
        _DAY, live_in="one_meal", live_in_value=_D("250.005"), live_in_charged=charged
    )
    result = _handle_board_taken(event, ctx)
    assert result.tfr_delta == _D(tfr)
    assert (result.inps_delta, result.irpef_delta) == (_D(0), _D(0))
    assert not result.items
    assert not result.intents
    if reason is None:
        assert not result.decisions
        (issue,) = result.issues
        assert issue.code == "live_in_board_charge_unstated"
        assert issue.fact == "live_in_charged"
        assert issue.blocks
        return
    assert not result.issues
    (decision,) = result.decisions
    assert decision.reason_code == reason
    assert decision.amount == _D("250.01")
    assert decision.inputs == {"live_in": "one_meal", "stated_value": _D("250.005")}
