"""Fringe and welfare benefits of a run: the item, the entry, the totals.

Metalmeccanico C3, 2026, no dependent children: the fringe threshold is
1,000.00 a year (L. 207/2024 art. 1 c. 390).  600.00 in March stays within
it; 600.00 more in April crosses it and the whole 1,200.00 of the year is
taxed in April (AdE circ. 4/E/2025 par. 2.7).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.events import FringeEvent, WelfareEvent
from ccnl_engine.inputs import FamilyComposition, PeriodState, Permanent
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.pay_item.facade import FringeBenefitItem

_ENGINE = PayrollEngine.bundled()


def _run(
    month: int,
    *events: FringeEvent | WelfareEvent,
    opening: PeriodState | None = None,
    family: FamilyComposition | None = None,
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(100)),
            facts=PeriodFacts(events=events, family_composition=family),
            opening_state=opening or PeriodState.zero(),
        )
    )


def _fringe(month: int, amount: str) -> FringeEvent:
    return FringeEvent(event_date=date(2026, month, 1), amount=Decimal(amount))


def test_a_fringe_within_the_threshold_keeps_the_running_totals() -> None:
    """600.00 in March: one item, nothing taxed, 600.00 recorded."""
    march = _run(3, _fringe(3, "600.00"), family=FamilyComposition())
    (item,) = (i for i in march.pay_items if isinstance(i, FringeBenefitItem))
    assert (item.quantity, item.threshold_annual) == (Decimal(1), Decimal(1000))
    assert (item.ytd_total, item.taxable_amount) == (Decimal(600), Decimal(0))
    (entry,) = (
        e for e in march.ledger_entries if e.account is AccountKind.NON_CASH_BENEFITS
    )
    assert entry.policy_decision_id
    fringe = march.closing_state.cash.fringe
    assert (fringe.value, fringe.taxed) == (Decimal(600), Decimal(0))


def test_a_fringe_above_the_threshold_taxes_the_year() -> None:
    """600.00 more in April: 1,200.00 taxed, the totals of the year after it."""
    march = _run(3, _fringe(3, "600.00"), family=FamilyComposition())
    april = _run(
        4, _fringe(4, "600.00"), opening=march.closing_state, family=FamilyComposition()
    )
    (item,) = (i for i in april.pay_items if isinstance(i, FringeBenefitItem))
    assert (item.ytd_total, item.taxable_amount) == (Decimal(1200), Decimal(1200))
    fringe = april.closing_state.cash.fringe
    assert (fringe.value, fringe.taxed) == (Decimal(1200), Decimal(1200))


def test_a_fringe_without_the_family_names_the_fact() -> None:
    """Children unknown: the threshold is undetermined, an issue says so."""
    march = _run(3, _fringe(3, "1500.00"))
    assert any(i.capability == "fringe_benefit" for i in march.issues)


def test_a_welfare_benefit_is_one_item_and_its_entry() -> None:
    """A welfare benefit of 200.00: one item and its non-cash entry."""
    march = _run(3, WelfareEvent(event_date=date(2026, 3, 1), amount=Decimal(200)))
    (item,) = (i for i in march.pay_items if i.kind == "welfare_item")
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(200))
    (entry,) = (
        e for e in march.ledger_entries if e.account is AccountKind.NON_CASH_BENEFITS
    )
    assert entry.policy_decision_id
