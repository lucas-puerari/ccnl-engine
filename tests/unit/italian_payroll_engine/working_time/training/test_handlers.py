"""The training hours outside the shift: the record and its rejections.

Turismo Federalberghi over its divisor of 172: a minimo of 1,720.00 is 10.00
an hour, so 6 hours are 60.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.events import TrainingHoursEvent
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.models import OneOffEarning
from italian_payroll_engine.pay_item.policies import (
    PolicyContext,
    PolicyResolver,
    _Rule,
)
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


def test_training_pays_one_earning_at_the_hourly_base() -> None:
    """Six hours at 1,720 / 172 are 60.00 without any premium."""
    ctx = _ctx(_apprentice())
    effect = _handle_training_hours(_EVENT, ctx)

    (item,) = effect.items
    assert isinstance(item, OneOffEarning)
    assert (item.quantity, item.amount) == (Decimal(6), Decimal("60.00"))
    assert (item.item_id, item.competence_period, item.payment_date) == (
        "course_training",
        ctx.cp,
        _PAYMENT,
    )


def test_training_posts_the_earning_to_cash() -> None:
    """The 60.00 is a cash earning linked to its item and ordinary policy."""
    effect = _handle_training_hours(_EVENT, _ctx(_apprentice()))

    assert effect.intents == [
        PostingIntent(
            entry_id="cash_course_training",
            source_item_id="course_training",
            pay_item_kind="one_off_earning",
            account=AccountKind.CASH_EARNINGS,
            amount=Decimal("60.00"),
            policy_decision_id="it/earning/ordinary",
        )
    ]


def test_training_decision_records_the_final_amount_and_its_rule() -> None:
    """The record explains the final 60.00 with the CCNL clause and its inputs."""
    effect = _handle_training_hours(_EVENT, _ctx(_apprentice()))

    rules = _CCNL.work_rules
    assert rules is not None
    assert rules.paid_training is not None
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal("60.00")
    assert decision.inputs == {"hours": Decimal(6), "hourly_base": Decimal(10)}
    assert decision.rule == "sample:work_rules.paid_training"
    assert rules.paid_training.provenance.location is not None
    assert decision.source == rules.paid_training.provenance.location


@pytest.mark.parametrize(
    ("excluded_axis", "expected"),
    [
        pytest.param(None, (60, 60, 60), id="ordinary"),
        pytest.param("contribution", (0, 60, 60), id="outside-inps"),
        pytest.param("tax", (60, 0, 60), id="exempt-irpef"),
        pytest.param("tfr", (60, 60, 0), id="outside-tfr"),
    ],
)
def test_only_the_bases_selected_by_the_policy_receive_training_pay(
    excluded_axis: str | None, expected: tuple[int, int, int]
) -> None:
    """Each base takes all 60.00 unless the policy excludes that axis."""
    ctx = _ctx(_apprentice())
    if excluded_axis is not None:
        rule = _Rule(
            policy_id="test/training",
            policy_version="1",
            kinds=("one_off_earning",),
            effective_from=date(2026, 1, 1),
            effective_until=None,
            contribution="excluded" if excluded_axis == "contribution" else "included",
            tax="exempt" if excluded_axis == "tax" else "ordinary",
            tfr="excluded" if excluded_axis == "tfr" else "included",
            cost="employee_cash",
            legal_basis="Test policy",
        )
        ctx = replace(ctx, resolver=PolicyResolver([rule]))

    effect = _handle_training_hours(_EVENT, ctx)

    assert (effect.inps_delta, effect.irpef_delta, effect.tfr_delta) == tuple(
        Decimal(amount) for amount in expected
    )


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
