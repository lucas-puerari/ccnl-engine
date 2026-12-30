"""Fourteenth-month payments measured over the calendar year of payment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollEngine, PayrollRun, PeriodResult
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentChange,
    EmploymentPeriod,
    FixedTerm,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
    year,
)
from tests.knowledge.italian_payroll_engine.extra_month.unpaid_period_cases import (
    absent,
)
from tests.knowledge.italian_payroll_engine.paths import reloaded

_ENGINE = PayrollEngine.bundled()
_CASES = [
    ("funivie-anef", "4", "1685.27", "1179.69", "842.63", "2022.32", "505.58"),
    (
        "autoferrotranvieri-internavigatori",
        "175",
        "1587.97",
        "952.79",
        "793.99",
        "1905.57",
        "476.39",
    ),
    ("federcasa", "B1", "1754.36", "1052.62", "877.18", "2105.23", "526.31"),
    (
        "elettrico-elettricita-futura",
        "B1",
        "1979.97",
        "1187.99",
        "989.98",
        "2375.96",
        "593.99",
    ),
]


def _worker(ccnl: str, level: str, hire: int, end: date | None = None) -> Employment:
    start = date(2026, hire, 1)
    worker = commercio_l4(EmploymentPeriod(start, end))
    return replace(
        worker,
        ccnl_id=ccnl,
        level_code=level,
        category=None,
        seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
    )


def _fourteenth(results: tuple[PeriodResult, ...]) -> PeriodResult:
    return next(
        r for r in results if r.run is not None and r.run.run_kind == "fourteenth"
    )


@pytest.mark.parametrize(
    ("ccnl", "level", "march", "late", "early", "whole", "refund"),
    _CASES,
    ids=[row[0] for row in _CASES],
)
def test_calendar_year_payment_and_settlement(
    ccnl: str,
    level: str,
    march: str,
    late: str,
    early: str,
    whole: str,
    refund: str,
) -> None:
    """Ten twelfths in June, six or seven in December, five on a May exit."""
    worker = _worker(ccnl, level, 3)
    calculated = _ENGINE.calculate_competence_year(year(worker))
    june = _fourteenth(calculated.period_results)
    assert june.run == PayrollRun.fourteenth(2026, 6)
    assert june.period_gross == Decimal(march)
    assert june.period_employer_cost >= june.period_gross
    expected_month = 7 if ccnl == "autoferrotranvieri-internavigatori" else 6
    assert june.payment_date.month == expected_month
    assert _ENGINE.calculate_period(
        replace(period(worker, 6), run=june.run)
    ).period_gross == Decimal(march)

    late_worker = _worker(ccnl, level, 6 if ccnl == "funivie-anef" else 7)
    december = _fourteenth(
        _ENGINE.calculate_competence_year(year(late_worker)).period_results
    )
    assert december.run == PayrollRun.fourteenth(2026, 12)
    assert december.payment_date.month == 12
    assert december.period_gross == Decimal(late)

    hired = date(2025, 7, 1)
    ended = replace(
        worker,
        employment_period=EmploymentPeriod(hired, date(2026, 5, 31)),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    may = _ENGINE.calculate_competence_year(year(ended)).period_results[-1]
    assert sum(
        i.amount
        for i in may.pay_items
        if i.kind == "extra_month_earning" and i.month_number == 14
    ) == Decimal(early)

    worker = _worker(ccnl, level, 1)
    results = _ENGINE.calculate_competence_year(year(worker)).period_results
    advance = _fourteenth(results)
    assert advance.period_gross == Decimal(whole)
    august = next(r for r in results if r.run == PayrollRun.regular(2026, 8))
    held = next(
        w
        for w in august.closing_state.accrual.extra_month_windows
        if w.kind is ExtraMonthKind.FOURTEENTH
    )
    assert held.matured == 8
    tfr = "1865.57" if ccnl == "autoferrotranvieri-internavigatori" else whole
    assert held.advance == (Decimal(12), Decimal(whole), Decimal(tfr))
    assert not any(
        i.item_id.startswith("extra_month_fourteenth_adjustment_")
        for r in results
        for i in r.pay_items
    )

    ended = _worker(ccnl, level, 1, date(2026, 9, 30))
    opening = reloaded(august.closing_state)
    closing = replace(period(ended, 9), opening_state=opening)
    september = _ENGINE.calculate_period(closing)
    assert next(
        i.amount
        for i in september.pay_items
        if i.item_id.startswith("extra_month_fourteenth_adjustment_")
    ) == -Decimal(refund)
    assert all(
        w.kind is not ExtraMonthKind.FOURTEENTH
        for w in september.closing_state.accrual.extra_month_windows
    )
    windows = tuple(
        replace(w, advance=None) for w in opening.accrual.extra_month_windows
    )
    baseline = _ENGINE.calculate_period(
        replace(
            closing,
            opening_state=replace(
                opening,
                accrual=replace(opening.accrual, extra_month_windows=windows),
            ),
        )
    )
    assert baseline.period_gross - september.period_gross == Decimal(refund)
    assert september.period_employer_cost < baseline.period_employer_cost


def test_funivie_departure_before_30_june_uses_final_pay() -> None:
    """Leaving on 29 June still earns six twelfths, all on the final payslip."""
    worker = _worker("funivie-anef", "4", 1, date(2026, 6, 29))
    results = _ENGINE.calculate_competence_year(year(worker)).period_results
    assert not any(r.run == PayrollRun.fourteenth(2026, 6) for r in results)
    amount = sum(
        i.amount
        for i in results[-1].pay_items
        if i.kind == "extra_month_earning" and i.month_number == 14
    )
    assert amount == Decimal("1011.17")


@pytest.mark.census("funivie-anef")
def test_funivie_apprentice_uses_the_june_training_pay() -> None:
    """The level 5 training basis is 1349.30 + 515.65, at ten twelfths."""
    worker = replace(_worker("funivie-anef", "4", 3), contract_type=Apprentice(3))
    june = replace(period(worker, 6), run=PayrollRun.fourteenth(2026, 6))
    assert _ENGINE.calculate_period(june).period_gross == Decimal("1554.13")


def test_funivie_known_end_does_not_advance_the_last_three_months() -> None:
    """In June, a September term pays 1504.59 x 9/12 + 517.73 x 9/12."""
    worker = replace(
        _worker("funivie-anef", "4", 1, date(2026, 9, 30)),
        contract_type=FixedTerm(),
    )
    results = _ENGINE.calculate_competence_year(year(worker)).period_results
    assert _fourteenth(results).period_gross == Decimal("1516.74")
    assert not any(
        i.item_id.startswith("extra_month_fourteenth_adjustment_")
        for i in results[-1].pay_items
    )


def test_elettrico_known_half_time_weights_the_remaining_months() -> None:
    """Six whole and six half-time months weigh nine twelfths of June pay."""
    worker = _worker("elettrico-elettricita-futura", "B1", 1)
    changed = EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20)))
    results = _ENGINE.calculate_competence_year(
        year(worker, changes=(changed,))
    ).period_results
    assert _fourteenth(results).period_gross == Decimal("1781.97")
    assert not any(
        i.item_id.startswith("extra_month_fourteenth_adjustment_")
        for i in results[-1].pay_items
    )


def test_federcasa_known_unpaid_july_removes_one_twelfth() -> None:
    """The plan advances eleven, not twelve, twelfths of 2084.39 + 20.84."""
    worker = _worker("federcasa", "B1", 1)
    unpaid = absent(date(2026, 7, 1), date(2026, 7, 31), 184, suspends=True)
    plan = year(worker)
    results = _ENGINE.calculate_competence_year(
        replace(
            plan,
            periods={7: replace(plan.default_facts, events=(unpaid,))},
        )
    ).period_results
    assert _fourteenth(results).period_gross == Decimal("1929.79")


def test_funivie_later_promotion_does_not_reprice_june_pay() -> None:
    """June level 4 pays 2022.32; July promotion changes later regular pay only."""
    worker = _worker("funivie-anef", "4", 1)
    changed = EmploymentChange(date(2026, 7, 1), level_code="3")
    results = _ENGINE.calculate_competence_year(
        year(worker, changes=(changed,))
    ).period_results
    assert _fourteenth(results).period_gross == Decimal("2022.32")
    assert not any(
        i.item_id.startswith("extra_month_fourteenth_adjustment_")
        for i in results[-1].pay_items
    )
