"""The training hours outside the shift: the record and its rejections.

Turismo Federalberghi over its divisor of 172: a minimo of 1,720.00 is 10.00
an hour, so 6 hours are 60.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import TrainingHoursEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.training.handlers import (
    _handle_training_hours,
)

_CCNL = load_ccnl("turismo-federalberghi")
_DAY = date(2026, 3, 10)
_PAYMENT = date(2026, 3, 27)
_EVENT = TrainingHoursEvent(_DAY, Decimal(6))
_CHAIN = MonthlyPayChain(base=Decimal(1720), seniority=Decimal(0), allowances=())


def _ctx(terms: HourlyTerms) -> _EventHandlerCtx:
    return _EventHandlerCtx(
        evt_id="course",
        cp=CompetencePeriod(year=2026, month=3),
        payment_date=_PAYMENT,
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=_PAYMENT),
        fringe_threshold=FringeThreshold(
            Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"
        ),
        cumulative_fringe=Decimal(0),
        cumulative_taxed=Decimal(0),
        hourly=terms,
    )


def _apprentice(chain: MonthlyPayChain | None = _CHAIN) -> HourlyTerms:
    return HourlyTerms(
        ccnl=_CCNL,
        chain=chain,
        level_code="4",
        apprentice=True,
        ruleset="sample",
    )


def test_the_hours_are_taxed_and_recorded_with_their_rule() -> None:
    """60.00 of taxable pay, posted under the policy of a one-off earning."""
    effect = _handle_training_hours(_EVENT, _ctx(_apprentice()))

    policy = bundled_policies().resolve(
        "one_off_earning", PolicyContext(year=2026, as_of=_PAYMENT)
    )
    assert policy is not None
    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.paid_training is not None
    (intent,) = effect.intents
    (decision,) = effect.decisions
    assert effect.irpef_delta == Decimal("60.00")
    assert intent.policy_decision_id == policy.policy_id
    assert decision.rule == "sample:work_rules.paid_training"
    assert rules.paid_training.provenance.location is not None
    assert decision.source == rules.paid_training.provenance.location


@pytest.mark.parametrize(
    "terms",
    [
        pytest.param(HourlyTerms(), id="no-clause"),
        pytest.param(HourlyTerms(ccnl=_CCNL), id="apprentices-only"),
    ],
)
def test_a_rejection_names_the_event_and_the_feature(terms: HourlyTerms) -> None:
    """No clause, or a clause of the apprentices for a qualified worker."""
    with pytest.raises(InvalidInputError, match="outside the shift") as raised:
        _handle_training_hours(_EVENT, _ctx(terms))

    assert raised.value.field == "TrainingHoursEvent"
    assert raised.value.feature == "paid_training"


def test_without_an_hourly_base_the_training_rule_is_missing() -> None:
    """No pay chain: the hour cannot be derived."""
    with pytest.raises(MissingRuleError, match="no verified hourly base") as raised:
        _handle_training_hours(_EVENT, _ctx(_apprentice(chain=None)))

    assert raised.value.feature == "paid_training"
