"""Alimentari, Art. 21 (source 11792ad3, pp. 52, 56, 58).

June 2026 inputs are the minima on p. 116, contingenza and EDR on p. 121,
and IAR on p. 118. At 3A they are 1746.84, 525.83, 10.33 and 95.26.
All expectations are gross monthly amounts, rounded by component.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_C = "alimentari-federalimentare"
_PAY = {
    "6": ("1204.74", "515.31", "10.33", "65.70"),
    "5": ("1325.21", "517.65", "10.33", "72.27"),
    "4": ("1445.65", "519.99", "10.33", "78.84"),
    "3": ("1566.16", "522.32", "10.33", "85.41"),
    "3A": ("1746.84", "525.83", "10.33", "95.26"),
    "2": ("1987.80", "530.51", "10.33", "108.40"),
    "1": ("2409.40", "538.70", "10.33", "131.39"),
}
_ITEMS = ("base_salary", "allowance_CONTINGENZA", "allowance_EDR", "allowance_IAR")


def _pay(level: str, apprentice: Apprentice) -> tuple[Decimal, ...]:
    year, month = divmod(2026 * 12 + 5 - apprentice.months_elapsed, 12)
    hired = date(year, month + 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=_C,
                level_code=level,
                contract_type=apprentice,
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                category=WorkerCategory.OPERAIO,
            ),
            employer=EmployerProfile(headcount=Headcount(60), subsector="carni"),
        )
    )
    items = {item.item_id: item.amount for item in result.pay_items}
    return tuple(items.get(f"{key}_2026-06-regular", Decimal(0)) for key in _ITEMS)


def _hand(level: str, factor: str = "1") -> tuple[Decimal, ...]:
    return tuple(
        (Decimal(amount) * Decimal(factor)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        for amount in _PAY[level]
    )


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("destination", "months", "paid_levels"),
    [
        ("5", (5, 6), ("6", "5")),
        ("4", (5, 6, 19, 20), ("6", "5", "5", "4")),
        ("3", (9, 10, 21, 22), ("5", "4", "4", "3")),
        ("3A", (9, 10, 21, 22), ("4", "3", "3", "3A")),
        ("2", (9, 10, 21, 22), ("3", "3A", "3A", "2")),
        ("1", (9, 10, 19, 20), ("3A", "2", "2", "1")),
    ],
    ids=["level-5", "level-4", "level-3", "level-3a", "level-2", "level-1"],
)
def test_professionalising_pay_at_transitions(
    destination: str, months: tuple[int, ...], paid_levels: tuple[str, ...]
) -> None:
    """At each boundary, value the month at the contractual paid grade."""
    for elapsed, paid in zip(months, paid_levels, strict=True):
        assert _pay(destination, Apprentice(elapsed)) == _hand(paid)


@pytest.mark.census("alimentari-federalimentare")
def test_first_level_training_includes_all_of_tem_and_iar() -> None:
    """Half the hours at school and half at 20% gives 10% of level 3A pay."""
    apprentice = Apprentice(
        9,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        track="qualifica",
        school_year=2,
        hours=DualHours(Decimal(80), Decimal(80), Decimal(0)),
    )
    assert _pay("2", apprentice) == _hand("3A", "0.10")


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("track", "year", "factor"),
    [
        ("qualifica", 2, "0.55"),
        ("qualifica", 3, "0.65"),
        ("diploma", 2, "0.55"),
        ("diploma", 3, "0.65"),
        ("diploma", 4, "0.70"),
        ("diploma", 5, "0.70"),
        ("diploma_dopo_qualifica", None, "0.70"),
        ("corso_integrativo", 1, "0.65"),
        ("corso_integrativo", 2, "0.70"),
        ("certificato_ifts", None, "0.70"),
    ],
    ids=[
        "qualifica-2",
        "qualifica-3",
        "diploma-2",
        "diploma-3",
        "diploma-4",
        "diploma-5",
        "post-qualification",
        "integrative-1",
        "integrative-2",
        "ifts",
    ],
)
def test_first_level_work_uses_the_school_year_table(
    track: str, year: int | None, factor: str
) -> None:
    """All hours are at work: each school year's share of full 3A pay."""
    apprentice = Apprentice(
        9,
        programme=ApprenticeshipProgramme.FIRST_LEVEL,
        track=track,
        school_year=year,
        hours=DualHours(Decimal(0), Decimal(0), Decimal(160)),
    )
    assert _pay("2", apprentice) == _hand("3A", factor)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("duration", "elapsed", "paid"),
    [(12, 3, "2"), (24, 11, "3A"), (24, 12, "2")],
    ids=["short", "long-first-half", "long-second-half"],
)
def test_higher_training_uses_the_underclassified_tem(
    duration: int, elapsed: int, paid: str
) -> None:
    """Half work at 100%, quarter employer training at 20%, quarter unpaid."""
    apprentice = Apprentice(
        elapsed,
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        programme_months=duration,
        hours=DualHours(Decimal(40), Decimal(40), Decimal(80)),
    )
    assert _pay("1", apprentice) == _hand(paid, "0.55")
