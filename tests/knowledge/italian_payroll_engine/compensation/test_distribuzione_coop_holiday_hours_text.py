"""Distribuzione cooperativa: the hours worked on a holiday with a superminimo.

Text of 22 December 2011 (CNEL 92765) art. 132 c. 1, p. 82: the hours of a
holiday are paid "come lavoro straordinario festivo nella misura e con le modalità
previste dagli artt. 126 e 187".  Art. 126 c. 1, p. 80: the hour on the
retribuzione di fatto of art. 184, which holds the individual elements, the 35%
on the retribuzione normale of art. 183, which does not.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import HolidayWorkEvent, HolidayWorkKind
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import amount, run


@pytest.mark.census("distribuzione-cooperativa-ancc")
@pytest.mark.parametrize(
    ("week", "extra", "hours", "premium"),
    [
        (38, 0, "85.53", "29.93"),
        (38, 300, "100.07", "29.93"),
        (40, 300, "98.29", "29.40"),
    ],
)
def test_the_superminimo_is_in_the_hour_and_not_in_the_35_per_cent(
    week: int, extra: int, hours: str, premium: str
) -> None:
    """Eight hours of Easter Monday: 2,064.02 / 165 x 8 = 100.07.

    Without the 300 euro 1,764.02 / 165 x 8 = 85.53; the premium 1,764.02 / 165
    x 8 x 0.35 = 29.93 in both.  At 40 hours the same over 168.
    """
    element = IndividualElement(code="superminimo", monthly=Decimal(300))
    result = run(
        4,
        HolidayWorkEvent(
            date(2026, 4, 6), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
        ),
        employment={
            "individual_elements": (element,) if extra else (),
            "full_time_weekly_hours": WeeklyHours(Decimal(week)),
        },
    )

    assert amount(result, "_evt0_hours") == Decimal(hours)
    assert amount(result, "_evt0") == Decimal(premium)
