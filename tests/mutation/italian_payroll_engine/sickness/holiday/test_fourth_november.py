"""4 November in a sickness or an injury, for a clause that names it.

Turismo art. 128 c. 5: the integration reaches "il cento per cento della
retribuzione giornaliera" on 4 November, no holiday of the calendar since
L. 54/1977.  In 2026 it is a Wednesday, in 2025 a Tuesday, in 2024 a
Monday, in 2029 a Sunday, paid by its own quota.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.holiday.rules import covered_target_holidays


def _november_fourths(year: int, *, named: bool | None) -> set[date]:
    stated = {} if named is None else {"includes_fourth_november": named}
    target = SicknessHoliday(
        rate=Decimal(1),
        provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        **stated,  # type: ignore[arg-type]
    )
    days = covered_target_holidays(target, load_national_holidays(), year)
    assert date(year, 12, 25) in days or date(year, 12, 25).weekday() == 6
    return {day for day in days if (day.month, day.day) == (11, 4)}


def test_the_clause_covers_it_in_the_three_years_an_episode_reaches() -> None:
    """The year of the run and the two before, on a weekday."""
    assert _november_fourths(2026, named=True) == {
        date(2024, 11, 4),
        date(2025, 11, 4),
        date(2026, 11, 4),
    }
    assert date(2029, 11, 4) not in _november_fourths(2029, named=True)


def test_a_clause_that_does_not_name_it_leaves_it_out() -> None:
    """The day is an ordinary sick day, by default too."""
    assert _november_fourths(2026, named=False) == set()
    assert _november_fourths(2026, named=None) == set()
