"""What the rating premium records, refuses and hands to the ordinary bonus."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.rating import handlers
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

_SANITA = load_ccnl("sanita-aran")


def _rule() -> tuple[date, Decimal]:
    work = _SANITA.work_rules
    assert work is not None
    assert work.rating_premium_floor is not None
    rule = work.rating_premium_floor
    return rule.valid_from, rule.share


def _context() -> _EventHandlerCtx:
    opening = event_context(
        CompetencePeriod(year=2026, month=3),
        date(2026, 3, 27),
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=date(2026, 3, 1)),
        fringe_threshold_of(
            load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
        ),
    )
    hourly = HourlyTerms(ccnl=_SANITA, ruleset="sanita-aran", version="v3")
    return replace(opening, evt_id="ev", hourly=hourly)


def _award(day: date) -> BonusEvent:
    return BonusEvent(day, Decimal(100), positive_rating_mean=Decimal(500))


def test_the_premium_is_paid_and_recorded_with_its_facts() -> None:
    """The floor applies from its first day on: a share of the mean of 500."""
    first, share = _rule()
    effect = handlers.handle_rating_bonus(_award(first), _context())
    (item,) = effect.items
    (decision,) = effect.decisions
    floor = (Decimal(500) * share).quantize(Decimal("0.01"))

    assert item.amount == Decimal(100) + floor
    assert decision.capability == "bonus"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "contractual_rating_premium"
    assert decision.rule == "sanita-aran:work_rules.rating_premium_floor"
    assert decision.rule_version == "v3"
    assert decision.amount == floor
    assert decision.inputs == {
        "award_before_premium": Decimal(100),
        "positive_rating_mean": Decimal(500),
        "share": share,
        "premium_floor": floor,
    }


def test_a_premium_without_a_clause_names_the_fact_stated() -> None:
    """The day before the floor starts, nothing supports it."""
    first, _ = _rule()

    with pytest.raises(InvalidInputError) as error:
        handlers.handle_rating_bonus(
            _award(date.fromordinal(first.toordinal() - 1)), _context()
        )

    assert (error.value.field, error.value.feature) == (
        "BonusEvent.positive_rating_mean",
        "bonus",
    )
