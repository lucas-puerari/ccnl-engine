"""Boundary cases for a step payable from the second fortnight."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.element.models import (
    ChainSeniority,
    ChainWorker,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.proration.rules import (
    anniversary_fraction,
    new_step_discount,
    prorated_seniority,
)
from italian_payroll_engine.seniority.maturation.rules import (
    seniority_months_at,
    step_service_date,
)
from italian_payroll_engine.seniority.models import (
    SeniorityIncrements,
    StepStart,
    StepTiming,
)

_PAY = date(2026, 3, 27)
_RULES = SeniorityIncrements(
    cadence_months=24,
    maximum_count=2,
    step_start=StepStart(default="half_month"),
    amount_by_level={
        "1": TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2020, 1, 1),
                    valid_until=None,
                    value=Decimal("53.20"),
                ),
            )
        )
    },
)


@pytest.mark.parametrize(
    ("ended", "cutoff"),
    [
        (None, date(2026, 3, 15)),
        (date(2026, 3, 15), date(2026, 2, 28)),
        (date(2026, 3, 16), date(2026, 3, 15)),
    ],
)
def test_second_fortnight_requires_employment_on_the_sixteenth(
    ended: date | None,
    cutoff: date,
) -> None:
    """The cutoff switches from last month to this month's fifteenth."""
    assert step_service_date(_PAY, "half_month", ended) == cutoff


@pytest.mark.parametrize(
    ("year", "day", "clock", "rate", "discount"),
    [
        (2024, 1, 24, "53.20", "26.60"),
        (2024, 15, 24, "53.21", "26.60"),
        (2024, 16, 23, "53.20", "0"),
        (2022, 15, 48, "53.20", "26.60"),
        (2020, 15, 72, "53.20", "0"),
    ],
)
def test_only_a_new_step_is_halved(
    year: int,
    day: int,
    clock: int,
    rate: str,
    discount: str,
) -> None:
    """Preexisting and capped steps are not prorated."""
    fact = SeniorityFact.since(date(year, 3, day), SenioritySource.EMPLOYER_RECORDS)
    assert new_step_discount(
        _RULES, "1", fact, clock, _PAY, Decimal(rate), paid_fraction=Decimal("0.5")
    ) == Decimal(discount)


@pytest.mark.parametrize(
    ("timing", "has_fact", "clock", "full", "expected"),
    [
        ("half_month", True, 48, "106.40", "79.80"),
        ("half_month", True, 47, "53.20", "53.20"),
        ("half_month", True, 24, "0", "0"),
        ("half_month", True, None, "106.40", "106.40"),
        ("half_month", False, 48, "106.40", "106.40"),
        ("next_month", True, 48, "106.40", "106.40"),
        ("maturation_day", True, 48, "106.40", "82.37"),
        ("maturation_day", True, 47, "53.20", "53.20"),
    ],
)
def test_fortnight_prices_only_an_eligible_new_step(
    timing: StepTiming,
    has_fact: bool,
    clock: int | None,
    full: str,
    expected: str,
) -> None:
    """Only data opting in with a complete clock can prorate a step."""
    rules = _RULES.model_copy(update={"step_start": StepStart(default=timing)})
    hired = date(2022, 3, 15)
    fact = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    service = ChainSeniority(
        months=47,
        increment_months=clock,
        level_started_on=None,
        career_months=None,
        fact=fact if has_fact else None,
    )
    worker = ChainWorker(
        category=None,
        roles=frozenset(),
        hired_on=hired,
        weekly_hours=None,
        full_time_weekly_hours=None,
    )
    assert prorated_seniority(
        rules, "1", service, worker, _PAY, Decimal(full)
    ) == Decimal(expected)


@pytest.mark.parametrize(
    ("pay", "day", "ended", "num", "den"),
    [
        (_PAY, 1, None, 31, 31),
        (_PAY, 15, None, 17, 31),
        (_PAY, 31, None, 1, 31),
        (date(2026, 2, 1), 29, None, 1, 28),
        (_PAY, 15, date(2026, 3, 14), 0, 14),
        (_PAY, 15, date(2026, 3, 15), 1, 15),
        (_PAY, 15, date(2026, 3, 20), 6, 20),
        (_PAY, 15, date(2026, 4, 14), 17, 31),
    ],
)
def test_calendar_share_at_maturation(
    pay: date,
    day: int,
    ended: date | None,
    num: int,
    den: int,
) -> None:
    """The anniversary and the end date count, even in a short month."""
    assert anniversary_fraction(pay, day, ended) == Decimal(num) / den


@pytest.mark.parametrize(
    ("ended", "months"),
    [
        (date(2026, 2, 27), 23),
        (date(2026, 2, 28), 24),
        (None, 24),
    ],
)
def test_leap_day_anniversary_is_the_last_day_of_february(
    ended: date | None,
    months: int,
) -> None:
    """A leaver before the last day has not yet completed the first step."""
    fact = SeniorityFact.since(date(2024, 2, 29), SenioritySource.EMPLOYER_RECORDS)
    assert (
        seniority_months_at(fact, date(2026, 2, 27), "maturation_day", ended) == months
    )


@pytest.mark.parametrize(
    ("hired", "adjustment", "clock", "discount"),
    [
        # Matured on 15 February: paid before March, so nothing is new.
        (date(2024, 2, 15), None, 24, "0"),
        # Two months taken off: 23 in February, the step matures in March.
        (date(2024, 1, 15), -2, 24, "26.60"),
    ],
)
def test_new_step_is_measured_against_the_previous_month(
    hired: date, adjustment: int | None, clock: int, discount: str
) -> None:
    """A step of the previous month, after any adjustment, is already due."""
    fact = replace(
        SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        step_months_adjustment=adjustment,
    )
    assert new_step_discount(
        _RULES, "1", fact, clock, _PAY, Decimal("53.20"), paid_fraction=Decimal("0.5")
    ) == Decimal(discount)


@pytest.mark.parametrize(
    ("hired", "clock", "discount"),
    [
        (date(2025, 3, 15), 12, "26.60"),
        (date(2025, 1, 15), 14, "0"),
    ],
)
def test_new_step_follows_the_first_cadence_of_the_level(
    hired: date, clock: int, discount: str
) -> None:
    """A level with a shorter first step matures it on its own cadence."""
    rules = _RULES.model_copy(update={"first_cadence_months_by_level": {"1": 12}})
    fact = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    assert new_step_discount(
        rules, "1", fact, clock, _PAY, Decimal("53.20"), paid_fraction=Decimal("0.5")
    ) == Decimal(discount)


@pytest.mark.parametrize(
    ("update", "category", "ended", "expected"),
    [
        # 13 days of 31 before the anniversary stay unpaid.
        ({}, None, None, "82.37"),
        # Leaving on the 20th: 6 days of 20 are paid.
        ({}, None, date(2026, 3, 20), "69.16"),
        # The category override halves the step.
        (
            {
                "step_start": StepStart(
                    default="next_month",
                    by_category={WorkerCategory.OPERAIO: "half_month"},
                )
            },
            WorkerCategory.OPERAIO,
            None,
            "79.80",
        ),
        # The second step of a level with a first cadence of one year.
        (
            {"first_cadence_months_by_level": {"1": 12}},
            None,
            None,
            "82.37",
        ),
    ],
)
def test_new_step_uses_the_worker_and_the_end_of_employment(
    update: dict[str, object],
    category: WorkerCategory | None,
    ended: date | None,
    expected: str,
) -> None:
    """The category picks the timing; the end date shortens the paid month."""
    rules = _RULES.model_copy(
        update={"step_start": StepStart(default="maturation_day"), **update}
    )
    first = rules.first_cadence_months_by_level.get("1", 24)
    hired = date(2022 if first == 24 else 2023, 3, 15)
    clock = 48 if first == 24 else 36
    service = ChainSeniority(
        months=clock,
        increment_months=clock,
        level_started_on=None,
        career_months=None,
        fact=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ended_on=ended,
    )
    worker = ChainWorker(
        category=category,
        roles=frozenset(),
        hired_on=hired,
        weekly_hours=None,
        full_time_weekly_hours=None,
    )
    assert prorated_seniority(
        rules, "1", service, worker, _PAY, Decimal("106.40")
    ) == Decimal(expected)
