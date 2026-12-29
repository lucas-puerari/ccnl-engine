"""Termination settles extra months and tax in the final employment month."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import CompetenceYearResult, PayrollEngine, TaxYearPlan
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, PeriodState
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
    year,
)


@pytest.mark.parametrize("ended_on", [date(2026, 6, 30), date(2026, 7, 15)])
@pytest.mark.parametrize("api", ["competence", "tax"])
def test_termination_settles_before_extra_month_payment(
    ended_on: date, api: str
) -> None:
    """The July payment is not due after June termination; July accrues anew."""
    engine = PayrollEngine.bundled()
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), ended_on))
    plan = year(employment)
    result = (
        engine.calculate_competence_year(plan)
        if api == "competence"
        else engine.calculate_tax_year(TaxYearPlan(2026, (plan,)))
    )
    runs = result.period_results
    fourteenth = [
        r for r in runs if r.run is not None and r.run.run_id == "2026-06-fourteenth"
    ]
    assert len(fourteenth) == (0 if ended_on.month == 6 else 1)
    if fourteenth:
        assert fourteenth[0].payment_date == date(2026, 7, 1)
    final = next(
        r
        for r in runs
        if r.run is not None and r.run.run_id == f"2026-{ended_on.month:02d}-regular"
    )
    ratei = {
        item.month_number: item.quantity
        for item in final.pay_items
        if item.kind == "extra_month_earning"
    }
    expected = Decimal(6) / 12 if ended_on.month == 6 else Decimal(1) / 12
    assert ratei[14] == expected
    assert final.closing_state.cash.conguaglio is not None
    assert final.run is not None
    assert final.closing_state.cash.conguaglio.run_id == final.run.identifier


def test_single_payslip_termination_liquidates_june_ratei() -> None:
    """A stand-alone June payslip also settles the July-due entitlement."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 30)))
    engine = PayrollEngine.bundled()
    state = PeriodState.zero()
    for month in range(1, 6):
        state = engine.calculate_period(
            replace(period(employment, month), opening_state=state)
        ).closing_state
    result = engine.calculate_period(
        replace(period(employment, 6), opening_state=state)
    )
    assert any(
        item.kind == "extra_month_earning"
        and item.month_number == 14
        and item.quantity == Decimal(6) / 12
        for item in result.pay_items
    )
    assert result.closing_state.cash.conguaglio is not None


@pytest.mark.census("commercio-confcommercio")
def test_facts_of_an_extra_month_paid_after_the_termination_are_rejected() -> None:
    """A bonus on the June fourteenth, paid on 1 July after a 30 June end.

    The run is not calculated: the 100.00 would be accepted and lost, so the
    plan is rejected and the error names the June payslip that settles it.
    """
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 30)))
    bonus = BonusEvent(event_date=date(2026, 6, 30), amount=Decimal(100))
    plan = replace(
        year(employment),
        periods={"2026-06-fourteenth": replace(RESIDENT_ALGHERO, events=(bonus,))},
    )

    with pytest.raises(InvalidInputError) as error:
        PayrollEngine.bundled().calculate_competence_year(plan)

    assert error.value.field == "CompetenceYearPlan.periods"
    assert "['2026-06-fourteenth']" in str(error.value)
    assert "put the facts on 2026-06-regular" in str(error.value)
    assert "2026-06-30" in str(error.value)


@pytest.mark.census("commercio-confcommercio")
def test_facts_of_an_extra_month_paid_before_the_termination_are_kept() -> None:
    """Ending on 15 July, the 1 July fourteenth is paid with its bonus."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 7, 15)))
    bonus = BonusEvent(event_date=date(2026, 6, 30), amount=Decimal(100))
    plan = replace(
        year(employment),
        periods={"2026-06-fourteenth": replace(RESIDENT_ALGHERO, events=(bonus,))},
    )

    result = PayrollEngine.bundled().calculate_competence_year(plan)

    fourteenth = next(
        r
        for r in result.period_results
        if r.run is not None and r.run.run_id == "2026-06-fourteenth"
    )
    assert any(item.amount == Decimal("100.00") for item in fourteenth.pay_items)


def test_a_fourteenth_deferred_past_the_termination_keeps_its_ratei() -> None:
    """Ending on 15 July, the June fourteenth moved to 20 July is not lost.

    The run paid after the termination is dropped, so the July payslip
    liquidates both the closed window (six twelfths, 891.88) and the
    twelfth of the new one (148.65): the gross of the year is unchanged.
    July is served fifteen days and counts whole (art. 208): the ferie are
    those of seven months, 15.17 days at 1/26 = 1,040.52, and the ex
    festivita 18.67 hours at 1/168 = 198.19.
    """
    engine = PayrollEngine.bundled()
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 7, 15)))
    ordinary = engine.calculate_competence_year(year(employment))
    deferred = engine.calculate_competence_year(
        year(employment, payment_dates={"2026-06-fourteenth": date(2026, 7, 20)})
    )

    def gross(result: CompetenceYearResult) -> Decimal:
        return sum((r.period_gross for r in result.period_results), Decimal(0))

    july = next(
        r
        for r in deferred.period_results
        if r.run is not None and r.run.run_id == "2026-07-regular"
    )
    fourteenths = sorted(
        (i.quantity, i.amount)
        for i in july.pay_items
        if i.kind == "extra_month_earning" and i.month_number == 14
    )
    ids = sorted(i.item_id for i in july.pay_items if i.kind == "extra_month_earning")
    assert ids == [
        "extra_month_fourteenth_2026-06_2026-07-regular",
        "extra_month_fourteenth_2026-07-regular",
        "extra_month_thirteenth_2026-07-regular",
    ]
    assert gross(deferred) == gross(ordinary) == Decimal("14914.15")
    assert fourteenths == [
        (Decimal(1) / 12, Decimal("148.65")),
        (Decimal(6) / 12, Decimal("891.88")),
    ]


def test_a_deferred_window_keeps_the_level_it_closed_at() -> None:
    """Promoted to level 3 on 1 July, ending on 15 July, fourteenth on 20 July.

    The window closed on 30 June keeps the level 4 pay (891.88, art. 221) as
    when it is paid on 1 July; the twelfth of the new window takes level 3
    (165.32): deferring the payment moves no euro.
    """
    engine = PayrollEngine.bundled()
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 7, 15)))
    promotion = (EmploymentChange(date(2026, 7, 1), level_code="3"),)
    on_time = engine.calculate_competence_year(year(employment, changes=promotion))
    deferred = engine.calculate_competence_year(
        year(
            employment,
            changes=promotion,
            payment_dates={"2026-06-fourteenth": date(2026, 7, 20)},
        )
    )
    july = next(
        r
        for r in deferred.period_results
        if r.run is not None and r.run.run_id == "2026-07-regular"
    )
    fourteenths = sorted(
        item.amount
        for item in july.pay_items
        if item.kind == "extra_month_earning" and item.month_number == 14
    )

    assert fourteenths == [Decimal("165.32"), Decimal("891.88")]
    assert sum((r.period_gross for r in deferred.period_results), Decimal(0)) == sum(
        (r.period_gross for r in on_time.period_results), Decimal(0)
    )
