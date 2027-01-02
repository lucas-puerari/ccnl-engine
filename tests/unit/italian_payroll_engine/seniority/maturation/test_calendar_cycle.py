"""Fixed January anniversaries, first fractional awards and their caps."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.models import JanuaryCycle
from italian_payroll_engine.seniority.maturation.rules import (
    cycle_paid_months,
    next_january_months,
    with_legacy_cycle,
)
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
)

_CYCLE = JanuaryCycle(anchor_year=2006)


@pytest.mark.parametrize(
    ("hire", "pay", "adjustment", "expected"),
    [
        (date(2025, 7, 17), date(2026, 12, 31), 0, 0),
        (date(2025, 7, 17), date(2027, 1, 1), 0, 18),
        (date(2025, 7, 18), date(2027, 1, 1), 0, 17),
        (date(2025, 7, 1), date(2027, 1, 1), 0, 18),
        (date(2025, 7, 17), date(2029, 12, 31), 1, 19),
        (date(2025, 7, 17), date(2030, 1, 1), 0, 54),
        (date(2025, 7, 17), date(2027, 1, 1), -19, 0),
        (date(2025, 7, 17), date(2027, 1, 1), -18, 0),
        (date(2025, 7, 17), date(2027, 1, 1), -17, 1),
        (date(1999, 1, 1), date(2005, 12, 31), 0, 0),
    ],
)
def test_only_completed_fixed_cycles_release_service(
    hire: date,
    pay: date,
    adjustment: int,
    expected: int,
) -> None:
    """The cycle counts whole months and a hire fraction of at least 15 days."""
    fact = SeniorityFact.since(hire, SenioritySource.EMPLOYER_RECORDS)
    ordinary = fact.months_in_month(pay.year, pay.month)
    assert (
        next_january_months(
            fact, pay, ordinary + adjustment, cycle=_CYCLE, cadence_months=36
        )
        == expected
    )


@pytest.mark.parametrize(
    ("pay", "expected"),
    [
        (date(2023, 6, 30), 0),
        (date(2023, 7, 1), 18),
        (date(2026, 6, 30), 18),
        (date(2026, 7, 1), 54),
        (date(2029, 6, 30), 54),
        (date(2029, 7, 1), 90),
    ],
)
def test_fixed_july_cycle(pay: date, expected: int) -> None:
    """The cycle releases the accumulated triennium only as July begins."""
    cycle = JanuaryCycle(anchor_year=2023, anchor_month=7)
    fact = SeniorityFact.since(date(2022, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    ordinary = fact.months_in_month(pay.year, pay.month)
    assert (
        next_january_months(fact, pay, ordinary, cycle=cycle, cadence_months=36)
        == expected
    )


@pytest.mark.parametrize(("day", "expected"), [(17, 24), (18, 23)])
def test_july_cycle_keeps_the_partial_hire_month_rule(day: int, expected: int) -> None:
    """Fifteen days in July count; fourteen do not."""
    cycle = JanuaryCycle(anchor_year=2023, anchor_month=7)
    fact = SeniorityFact.since(date(2024, 7, day), SenioritySource.EMPLOYER_RECORDS)
    pay = date(2026, 7, 1)
    assert (
        next_january_months(fact, pay, 23, cycle=cycle, cadence_months=36) == expected
    )


@pytest.mark.parametrize("legacy", [False, None, True])
def test_only_an_explicit_legacy_fact_switches_the_configured_cycle(
    legacy: bool | None,
) -> None:
    """The ordinary January cadence and rates remain intact without the fact."""
    ccnl = load_ccnl("igiene-ambientale-utilitalia")
    effective = with_legacy_cycle(ccnl, legacy)
    rules = effective.parameters.seniority_increments
    if legacy is True:
        assert rules.january_cycle == JanuaryCycle(anchor_year=2023, anchor_month=7)
        assert rules.cadence_months == 36
        assert (
            rules.amount_by_level
            == ccnl.parameters.seniority_increments.amount_by_level
        )
    else:
        assert effective is ccnl
        assert rules.january_cycle == _CYCLE


def test_an_unconfigured_schedule_does_not_read_the_legacy_fact() -> None:
    """The field can apply to an unrelated rule without altering this cycle."""
    ccnl = load_ccnl("farmacie-municipalizzate-assofarm")
    assert with_legacy_cycle(ccnl, True) is ccnl


@pytest.mark.parametrize(
    ("includes_partial", "months", "count", "amount"),
    [
        (True, 0, 0, "0"),
        (True, 1, 1, "1.10"),
        (True, 23, 1, "25.40"),
        (True, 24, 1, "26.50"),
        (True, 25, 2, "27.60"),
        (True, 47, 2, "51.90"),
        (True, 48, 2, "53.00"),
        (True, 49, 2, "27.60"),
        (True, 71, 2, "51.90"),
        (False, 47, 2, "51.90"),
        (False, 49, 2, "53.00"),
        (False, 48, 2, "53.00"),
    ],
)
def test_prorated_award_and_ceiling(
    includes_partial: bool,
    months: int,
    count: int,
    amount: str,
) -> None:
    """A fraction may use a slot (pharmacies) or only the money cap (waste)."""
    pay = date(2026, 1, 1)
    rules = SeniorityIncrements(
        cadence_months=24,
        maximum_count=2,
        effective_from="next_january",
        january_cycle=JanuaryCycle(
            anchor_year=2014, partial_counts_as_step=includes_partial
        ),
        amount_by_level={
            "L": TimeSeries(
                periods=(
                    ValidityPeriod(
                        valid_from=pay,
                        valid_until=None,
                        value=Decimal("26.50"),
                    ),
                )
            )
        },
    )
    assert _resolve_seniority_count(rules, "L", None, months) == count
    assert _seniority_amount(
        rules,
        "L",
        count,
        pay,
        worker_category=None,
        is_apprentice=False,
        seniority_months=months,
    ) == Decimal(amount)


@pytest.mark.parametrize(
    ("effective_from", "cadence"), [(None, 24), ("next_january", 23)]
)
@pytest.mark.parametrize("legacy", [False, True])
def test_calendar_cycle_needs_january_and_whole_years(
    effective_from: Literal["next_january"] | None,
    cadence: int,
    legacy: bool,
) -> None:
    """The cycle extends the January mode and cannot divide a year."""
    with pytest.raises(ValueError, match="whole years"):
        SeniorityIncrements(
            cadence_months=cadence,
            maximum_count=0,
            amount_by_level={},
            effective_from=effective_from,
            january_cycle=None if legacy else _CYCLE,
            legacy_cycle=_CYCLE if legacy else None,
        )


@pytest.mark.parametrize(
    ("month", "valid"), [(0, False), (1, True), (12, True), (13, False)]
)
def test_cycle_month_is_on_the_calendar(month: int, valid: bool) -> None:
    """The boundary month is inclusive from January to December."""
    if valid:
        assert JanuaryCycle(anchor_year=2023, anchor_month=month).anchor_month == month
    else:
        with pytest.raises(ValueError, match="anchor_month"):
            JanuaryCycle(anchor_year=2023, anchor_month=month)


def test_no_fraction_survives_a_zero_cap() -> None:
    """A prorated award still needs a nonzero step maximum."""
    cycle = JanuaryCycle(anchor_year=2014, partial_counts_as_step=True)
    assert cycle_paid_months(cycle, 6, 24, 0) == 0
