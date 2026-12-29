"""Area Meccanica artigianato, arts. 26 and 27: the course of an apprenticeship.

EBNA print of 2026, PDF pages.

- Art. 27 point 9 (p. 141): the half years at 70, 70, 75, 78, 80, 85, 88, 92, 100 and
  100%; "in nessun caso" more than the net of the qualified worker.  Point 7 (p.
  139): five years, three in administration, two at the switchboard, six or twelve
  months less with a title.  Point 8 (p. 140): the suspensions of more than 15 days,
  sixty in all, move the end and count for the half years.
- Art. 26, accord of 1 February 2018 (pp. 132-133): first level 45, 55, 60 and 70% by
  year, third level 70% then 80%; 10% in the training at the firm, nothing at school;
  a year not passed keeps "la percentuale retributiva percepita durante l'anno
  precedente".

Level 4 in March 2026: 1,656.98; the qualified worker keeps 90.81% of it and an
apprentice 94.16%: at most 1,598.03.  With 60 school, 20 training and 80 work hours the
first level has 45% of (80 + 20 x 10%) / 160 = 51.25%, 382.14: the training is
paid "10 per cento di quella che gli sarebbe dovuta" (p. 131), the pay of the year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL


def _pay(apprentice: Apprentice, level: str = "4", hired: date | None = None) -> str:
    result = crafts_run(
        level=level,
        category=WorkerCategory.IMPIEGATO,
        contract_type=apprentice,
        employment_period=EmploymentPeriod(hired or date(2024, 7, 1)),
    )
    return str(posted(result)["base_salary"])


@pytest.mark.parametrize(
    ("track", "level", "months", "pay"),
    [
        ("operai", "4", 0, "1159.89"),
        ("operai", "4", 11, "1159.89"),
        ("operai", "4", 12, "1242.74"),
        ("operai", "4", 18, "1292.44"),
        ("operai", "4", 24, "1325.58"),
        ("operai", "4", 30, "1408.43"),
        ("operai", "4", 36, "1458.14"),
        ("operai", "4", 42, "1524.42"),
        ("operai", "4", 48, "1598.03"),
        ("operai", "4", 59, "1598.03"),
        ("impiegati", "4", 11, "1159.89"),
        ("impiegati", "4", 12, "1242.74"),
        ("impiegati", "4", 18, "1325.58"),
        ("impiegati", "4", 24, "1408.43"),
        ("impiegati", "4", 30, "1491.28"),
        ("impiegati_centralinisti", "5", 11, "1117.14"),
        ("impiegati_centralinisti", "5", 12, "1196.93"),
        ("impiegati_centralinisti", "5", 18, "1276.73"),
    ],
)
def test_each_half_year(track: str, level: str, months: int, pay: str) -> None:
    """The month after ``months``, at the first of a percentage and before it."""
    assert _pay(Apprentice(months_elapsed=months, track=track), level) == pay


@pytest.mark.parametrize(
    ("suspensions", "pay"),
    [
        ((), "1595.91"),
        ((59,), "1595.91"),
        ((60,), "1539.13"),
        ((30, 30), "1539.13"),
        ((50, 10), "1595.91"),
    ],
    ids=["none", "59", "60", "two-periods", "one-of-ten"],
)
def test_the_suspensions_of_sixty_days(suspensions: tuple[int, ...], pay: str) -> None:
    """The two years of the switchboard end on 28 February 2026, or go on.

    Hired from the benefit of unemployment.  The half years do not stop: March is at
    the net of the qualified worker, 1,595.91 x 0.9081 / 0.9416 when it goes on.
    """
    found = _pay(
        Apprentice(
            months_elapsed=24,
            track="impiegati_centralinisti",
            suspension_days=suspensions,
            hired_on_unemployment_benefit=True,
        ),
        "5",
        date(2024, 3, 1),
    )

    assert found == pay


@pytest.mark.parametrize(
    ("ends", "pay"),
    [(date(2026, 2, 28), "1656.98"), (date(2026, 9, 30), "1524.42")],
    ids=["a-year-less", "six-months-less"],
)
def test_the_shorter_training_of_who_has_a_title(ends: date, pay: str) -> None:
    """The caller states the end; the months keep their half year until then."""
    apprentice = Apprentice(
        months_elapsed=48 if pay == "1656.98" else 42,
        track="operai",
        training_ends_on=ends,
        hired_on_unemployment_benefit=True,
    )

    assert _pay(apprentice, hired=date(2022, 3, 1)) == pay


@pytest.mark.parametrize(
    ("programme", "months", "total", "pay"),
    [
        (_FIRST, 0, 48, "382.14"),
        (_FIRST, 12, 48, "467.06"),
        (_FIRST, 24, 48, "509.52"),
        (_FIRST, 36, 48, "594.44"),
        (_THIRD, 11, 24, "594.44"),
        (_THIRD, 12, 24, "679.36"),
        (_THIRD, 0, 12, "679.36"),
    ],
)
def test_the_hours_at_school_and_at_the_firm(
    programme: ApprenticeshipProgramme, months: int, total: int, pay: str
) -> None:
    """The work by year or by half, the training at 10%, the school at nothing."""
    apprentice = Apprentice(
        months,
        programme=programme,
        hours=DualHours(Decimal(60), Decimal(20), Decimal(80)),
        programme_months=total,
    )

    assert _pay(apprentice) == pay


def test_a_year_not_passed_keeps_the_share() -> None:
    """The second year at 45%: 382.14, not 467.06."""
    apprentice = Apprentice(
        18,
        programme=_FIRST,
        hours=DualHours(Decimal(60), Decimal(20), Decimal(80)),
        programme_months=48,
        advancement_held=True,
    )

    assert _pay(apprentice) == "382.14"
