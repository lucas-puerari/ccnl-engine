"""Direct checks of the daily meal value, posting and contribution bases."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import (
    SalaryGapKind,
    TimeSeries,
    ValidityPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.meal.handlers import _handle_meal_indennity
from italian_payroll_engine.compensation.meal.inputs import MealIndennityEvent
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.ledger.models import AccountKind
from tests.mutation.italian_payroll_engine.absence.insured.public.builders import (
    context,
)

_SWITCH = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("config", "event_day", "daily", "amount"),
    [
        ("stated", date(2026, 3, 1), "2.115", "6.35"),
        ("stated", _SWITCH, "2.337", "7.01"),
        ("stated", date(2026, 3, 31), "2.337", "7.01"),
        ("stated", date(2025, 12, 31), None, None),
        ("gap", date(2026, 3, 9), None, None),
        ("no_rate", _SWITCH, None, None),
        ("no_agreement", _SWITCH, None, None),
    ],
)
def test_dated_value_and_its_posting(
    config: str, event_day: date, daily: str | None, amount: str | None
) -> None:
    """Three meals at 2.115 or 2.337 round once to 6.35 or 7.01."""
    ctx = context()
    earlier = (
        ValidityPeriod(
            valid_from=date(2026, 1, 1),
            valid_until=_SWITCH,
            value=None,
            gap_kind=SalaryGapKind.MISSING,
        )
        if config == "gap"
        else ValidityPeriod(
            valid_from=date(2026, 1, 1), valid_until=_SWITCH, value=Decimal("2.115")
        )
    )
    later = ValidityPeriod(valid_from=_SWITCH, valid_until=None, value=Decimal("2.337"))
    ccnl = load_ccnl("lavoro-domestico-non-convivente")
    params = ccnl.parameters.model_copy(
        update={
            "meal_indennity_daily": None
            if config == "no_rate"
            else TimeSeries(periods=(earlier, later))
        }
    )
    ctx = replace(
        ctx,
        hourly=replace(
            ctx.hourly,
            ccnl=None
            if config == "no_agreement"
            else ccnl.model_copy(update={"parameters": params}),
            ruleset="ccnl/fixture",
            version="1",
        ),
    )
    event = MealIndennityEvent(event_day, 3)
    if amount is None:
        with pytest.raises(InvalidInputError) as caught:
            _handle_meal_indennity(event, ctx)
        assert (caught.value.code, caught.value.field, caught.value.feature) == (
            "invalid_input",
            "MealIndennityEvent",
            "meal_indennity",
        )
        return
    found = _handle_meal_indennity(event, ctx)
    (item,) = found.items
    (intent,) = found.intents
    (decision,) = found.decisions
    paid = Decimal(amount)
    assert (item.quantity, item.amount, item.item_id) == (Decimal(3), paid, ctx.evt_id)
    assert (item.competence_period, item.payment_date) == (ctx.cp, ctx.payment_date)
    assert (intent.entry_id, intent.source_item_id, intent.pay_item_kind) == (
        f"cash_{ctx.evt_id}",
        ctx.evt_id,
        "fixed_allowance_earning",
    )
    assert (intent.account, intent.amount) == (AccountKind.CASH_EARNINGS, paid)
    assert intent.policy_decision_id is not None
    assert (found.inps_delta, found.irpef_delta, found.tfr_delta) == (
        paid,
        paid,
        Decimal(0),
    )
    assert (decision.rule, decision.rule_version, decision.status) == (
        "ccnl/fixture:meal_indennity",
        "1",
        CalculationStatus.FINAL,
    )
    assert (decision.capability, decision.reason_code, decision.amount) == (
        "meal_indennity",
        "meal_indennity_paid",
        paid,
    )
    assert daily is not None
    assert dict(decision.inputs) == {"days": Decimal(3), "daily_value": Decimal(daily)}
