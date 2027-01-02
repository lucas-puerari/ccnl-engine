"""Fixed January anniversaries, first fractional awards and their caps."""

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.seniority.maturation.models import JanuaryCycle
from italian_payroll_engine.seniority.maturation.rules import (
    cycle_paid_months,
    next_january_months,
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
def test_calendar_cycle_needs_january_and_whole_years(
    effective_from: Literal["next_january"] | None,
    cadence: int,
) -> None:
    """The cycle extends the January mode and cannot divide a year."""
    with pytest.raises(ValueError, match="whole years"):
        SeniorityIncrements(
            cadence_months=cadence,
            maximum_count=0,
            amount_by_level={},
            effective_from=effective_from,
            january_cycle=_CYCLE,
        )


def test_no_fraction_survives_a_zero_cap() -> None:
    """A prorated award still needs a nonzero step maximum."""
    cycle = JanuaryCycle(anchor_year=2014, partial_counts_as_step=True)
    assert cycle_paid_months(cycle, 6, 24, 0) == 0
