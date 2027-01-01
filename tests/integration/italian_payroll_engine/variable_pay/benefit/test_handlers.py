"""Fringe and welfare benefits of a run: the item, the entry, the totals.

Metalmeccanico C3, 2026, no dependent children: the fringe threshold is
1,000.00 a year (L. 207/2024 art. 1 c. 390).  600.00 in March stays within
it; 600.00 more in April crosses it and the whole 1,200.00 of the year is
taxed in April (AdE circ. 4/E/2025 par. 2.7).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.events import FringeEvent, WelfareEvent
from italian_payroll_engine.inputs import FamilyComposition, PeriodState, Permanent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FringeBenefitItem

_ENGINE = PayrollEngine.bundled()


def _run(
    month: int,
    *events: FringeEvent | WelfareEvent,
    opening: PeriodState | None = None,
    family: FamilyComposition | None = None,
) -> PeriodResult:
    """Calculate a 2026 regular month.

    Returns:
        The payroll result for the given events, family, and opening state.
    """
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
    """Make a benefit event on the first day of a 2026 month.

    Returns:
        The fringe event for the given amount and month.
    """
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
    (decision,) = (d for d in april.decisions if d.capability == "fringe_benefit")
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal(1200)
    assert decision.inputs["retroactive_amount"] == Decimal(600)


def test_a_second_taxed_fringe_preserves_the_taxed_accumulator() -> None:
    """AdE 4/E/2025 par. 2.7: after 1,200 taxed, another 300 taxes only 300."""
    march = _run(3, _fringe(3, "1200.00"), family=FamilyComposition())
    april = _run(
        4, _fringe(4, "300.00"), opening=march.closing_state, family=FamilyComposition()
    )
    (item,) = (i for i in april.pay_items if isinstance(i, FringeBenefitItem))
    assert (item.amount, item.ytd_total, item.taxable_amount) == (
        Decimal(300),
        Decimal(1500),
        Decimal(300),
    )
    fringe = april.closing_state.cash.fringe
    assert (fringe.value, fringe.taxed) == (Decimal(1500), Decimal(1500))
    (decision,) = (d for d in april.decisions if d.capability == "fringe_benefit")
    assert decision.reason_code == "above_threshold"
    assert decision.inputs["taxed_before"] == Decimal(1200)
    assert decision.amount == Decimal(300)


def test_two_fringe_events_in_one_month_cross_the_annual_limit() -> None:
    """AdE 4/E/2025 par. 2.7: 600 + 600 crosses 1,000; tax 1,200 once."""
    result = _run(
        3, _fringe(3, "600.00"), _fringe(3, "600.00"), family=FamilyComposition()
    )
    items = [i for i in result.pay_items if isinstance(i, FringeBenefitItem)]
    assert [(i.ytd_total, i.taxable_amount) for i in items] == [
        (Decimal(600), Decimal(0)),
        (Decimal(1200), Decimal(1200)),
    ]
    assert result.benefit_breakdown.inps_base == Decimal(1200)
    assert result.closing_state.cash.fringe.taxed == Decimal(1200)


def test_two_taxable_events_in_one_month_do_not_tax_the_first_twice() -> None:
    """AdE 4/E/2025 par. 2.7: 1,200 then 300 taxes 1,200 then 300."""
    result = _run(
        3, _fringe(3, "1200.00"), _fringe(3, "300.00"), family=FamilyComposition()
    )
    items = [i for i in result.pay_items if isinstance(i, FringeBenefitItem)]
    assert [(i.ytd_total, i.taxable_amount) for i in items] == [
        (Decimal(1200), Decimal(1200)),
        (Decimal(1500), Decimal(300)),
    ]
    assert result.benefit_breakdown.inps_base == Decimal(1500)
    assert result.closing_state.cash.fringe.value == Decimal(1500)
    assert result.closing_state.cash.fringe.taxed == Decimal(1500)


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
