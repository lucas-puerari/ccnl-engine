"""What the rating premium records, refuses and hands to the ordinary bonus."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.variable_pay.rating import handlers
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_SANITA = load_ccnl("sanita-aran")


def _rule() -> tuple[date, Decimal]:
    work = _SANITA.work_rules
    assert work is not None
    assert work.rating_premium_floor is not None
    rule = work.rating_premium_floor
    return rule.valid_from, rule.share


def _context() -> Mock:
    hourly = HourlyTerms(ccnl=_SANITA, ruleset="sanita-aran", version="v3")
    return Mock(spec=_EventHandlerCtx, hourly=hourly)


def _award(day: date) -> BonusEvent:
    return BonusEvent(day, Decimal(100), positive_rating_mean=Decimal(500))


def test_the_premium_is_recorded_with_the_facts_it_comes_from(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The floor applies from its first day on: a share of the mean of 500."""
    standard = Mock(return_value=EventEffect())
    monkeypatch.setattr(handlers, "_handle_standard", standard)
    first, share = _rule()
    context = _context()
    effect = handlers.handle_rating_bonus(_award(first), context)
    (decision,) = effect.decisions
    floor = (Decimal(500) * share).quantize(Decimal("0.01"))

    assert standard.call_args.args[1] is context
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
