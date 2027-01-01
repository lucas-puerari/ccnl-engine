"""The piecework handler: what it posts, records and notices.

Federmeccanica C3 on a minimo of 1,730 and a divisor of 173 is 10.00 an hour,
and its least profit is 0.97% of it: 9.70 for 100 hours.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import PieceworkEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.services import _require_resolution
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.piecework.handlers import _handle_piecework
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx

_DAY = date(2026, 9, 30)
_PAYDAY = date(2026, 9, 27)
_CCNL = "metalmeccanico-federmeccanica"
_CHAIN = MonthlyPayChain(base=Decimal(1730), seniority=Decimal(0), allowances=())
_ZERO = Decimal(0)


def _ctx(ccnl_id: str = _CCNL, level: str = "C3") -> _EventHandlerCtx:
    opening = event_context(
        CompetencePeriod(year=2026, month=9),
        _PAYDAY,
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=date(2026, 9, 1)),
        fringe_threshold_of(
            load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
        ),
    )
    hourly = HourlyTerms(
        ccnl=load_ccnl(ccnl_id),
        chain=_CHAIN,
        level_code=level,
        ruleset=ccnl_id,
        version="v7",
    )
    return replace(opening, evt_id="ev", hourly=hourly)


def _event(profit: str, **facts: object) -> PieceworkEvent:
    return PieceworkEvent(_DAY, Decimal(100), Decimal(profit), **facts)  # type: ignore[arg-type]


def _items(effect: EventEffect) -> list[tuple[str, str, Decimal]]:
    return [(i.item_id, i.source, i.amount) for i in effect.items]


def test_a_profit_under_the_least_is_topped_up_and_posted() -> None:
    """5.00 against 9.70: 5.00 of profit and 4.70 up to the least."""
    ctx = _ctx()
    effect = _handle_piecework(_event("5"), ctx)

    assert _items(effect) == [
        ("ev_piecework", "piecework profit", Decimal("5.00")),
        (
            "ev_piecework_minimum",
            "piecework profit up to the least due",
            Decimal("4.70"),
        ),
    ]
    assert {(i.quantity, i.payment_date) for i in effect.items} == {
        (Decimal(100), _PAYDAY)
    }
    policy = _require_resolution(ctx.resolver, "commission_earning", ctx.context)
    assert [
        (
            p.entry_id,
            p.source_item_id,
            p.pay_item_kind,
            p.account,
            p.amount,
            p.policy_decision_id,
        )
        for p in effect.intents
    ] == [
        (
            f"cash_{item}",
            item,
            "commission_earning",
            AccountKind.CASH_EARNINGS,
            Decimal(amount),
            policy.policy_id,
        )
        for item, amount in (("ev_piecework", "5"), ("ev_piecework_minimum", "4.70"))
    ]
    assert effect.inps_delta == Decimal("9.70")
    assert effect.irpef_delta == Decimal("9.70")
    assert effect.tfr_delta == Decimal("9.70")


def test_the_decision_of_a_top_up_records_how_it_was_reached() -> None:
    """The decision holds the facts the 9.70 comes from."""
    ctx = _ctx()
    (decision,) = _handle_piecework(_event("5"), ctx).decisions

    assert decision.capability == "piecework"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "piecework_topped_up"
    assert decision.rule == f"{_CCNL}:work_rules.piecework"
    assert decision.rule_version == "v7"
    assert decision.amount == Decimal("9.70")
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.piecework is not None
    assert decision.source == work.piecework.provenance.location
    assert decision.source is not None
    assert decision.inputs == {
        "hours": Decimal(100),
        "profit": Decimal("5.00"),
        "hourly_minimum": Decimal(10),
        "minimum_share": Decimal("0.0097"),
        "guarantee": "none",
        "guaranteed_hourly": "none",
        "least_profit": Decimal("9.70"),
    }


def test_a_level_without_a_share_is_paid_the_profit_alone() -> None:
    """B2 has no percentage: nothing to top up and no advance to notice."""
    effect = _handle_piecework(_event("30"), _ctx(level="B2"))
    (decision,) = effect.decisions

    assert _items(effect) == [("ev_piecework", "piecework profit", Decimal("30.00"))]
    assert decision.reason_code == "piecework_paid"
    assert decision.inputs["minimum_share"] == "none"
    assert effect.issues == []


def test_hours_that_hold_the_average_say_so() -> None:
    """Hours not worked by piecework: the whole average of 2.00 for 100 hours."""
    effect = _handle_piecework(
        _event("0", guarantee="average", average_profit=Decimal(2)), _ctx()
    )
    (decision,) = effect.decisions

    assert _items(effect) == [
        (
            "ev_piecework_average",
            "average piecework profit",
            Decimal("200.00"),
        )
    ]
    assert decision.reason_code == "piecework_average_paid"
    assert decision.inputs["guarantee"] == "average"
    assert decision.inputs["guaranteed_hourly"] == Decimal(2)


@pytest.mark.parametrize(
    ("profit", "advance", "paid"),
    [
        pytest.param("30", "20", ["10.00"], id="profit-over-the-least"),
        pytest.param("5", "2", ["3.00", "4.70"], id="topped-up"),
    ],
)
def test_the_advances_of_a_job_are_taken_off(
    profit: str, advance: str, paid: list[str]
) -> None:
    """The earlier periods paid the advance: only the rest is due now."""
    effect = _handle_piecework(_event(profit, already_paid=Decimal(advance)), _ctx())

    assert [i.amount for i in effect.items] == [Decimal(a) for a in paid]
    assert effect.decisions[0].inputs["already_paid"] == Decimal(advance)
    assert effect.issues == []


def test_advances_over_what_is_due_are_noticed() -> None:
    """50.00 advanced against 30.00 due: 20.00 stay with the worker."""
    effect = _handle_piecework(_event("30", already_paid=Decimal(50)), _ctx())

    assert effect.items == []
    (issue,) = effect.issues
    assert issue.code == "piecework_advances_exceed_job"
    assert "by 20.00" in issue.message


def test_a_ccnl_without_the_clause_names_the_day_of_the_event() -> None:
    """Commercio has no piecework rules."""
    with pytest.raises(MissingRuleError) as error:
        _handle_piecework(_event("5"), _ctx("commercio-confcommercio"))

    assert error.value.as_of == _DAY


@pytest.mark.census("metalmeccanico-confapi")
def test_the_notice_of_the_other_table() -> None:
    """Confapi level 5: 1.50% in the goldsmiths' firms, the roles not stated."""
    result = run(9, PieceworkEvent(date(2026, 9, 30), Decimal(10), Decimal(5)))
    (issue,) = [i for i in result.issues if i.code == "piecework_other_minimum"]

    assert issue.capability == "piecework"
    assert issue.message == (
        "the CCNL sets the minimum profit of the role 'oreficeria' at 1.50% of the "
        "minimo, and the amounts shown do not: state it in Employment.roles if it "
        "is the case, or an empty set if not"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
