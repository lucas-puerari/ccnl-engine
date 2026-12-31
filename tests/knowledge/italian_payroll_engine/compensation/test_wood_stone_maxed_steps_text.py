"""2024 signed renewal arts. 45 and 45 bis, PDF pp. 4-5."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.seniority.earned.models import EarnedIncrements
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("subsector", "level", "old_step"),
    [
        ("legno", "D", Decimal("9.296")),
        ("legno_pmi", "D", Decimal("9.296")),
        ("lapidei", "5", Decimal("7.75")),
        ("lapidei_pmi", "5", Decimal("7.75")),
    ],
)
@pytest.mark.parametrize(
    "hired",
    [
        date(2010, 1, 1),
        date(2014, 12, 1),
        date(2014, 12, 2),
        date(2014, 12, 31),
        date(2015, 1, 1),
    ],
)
def test_fifth_step_around_the_cutoff(
    subsector: str, level: str, old_step: Decimal, hired: date
) -> None:
    """Five old steps and EUR 5, or four old steps and one at the new amount.

    Hired by 1 December 2014 the worker was paid the fifth step in December
    2024: 5 x 9.296 + 5 = 51.48.  Hired later the fifth step is first paid
    in January 2025 at the new amount: 4 x 9.296 + 14.296 = 51.48, without
    a further EUR 5.  For stone 5, 5 x 7.75 + 5 = 43.75.
    """
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(hired),
    )
    assert amounts(result, "seniority_") == [
        (old_step * 5 + Decimal(5)).quantize(Decimal("0.01"))
    ]


def test_four_steps_take_no_raise() -> None:
    """Hired in 2017, four steps in January 2026: 3 x 9.296 + 14.296 = 42.18."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2017, 1, 1)),
    )
    assert amounts(result, "seniority_") == [Decimal("42.18")]


def test_attested_four_steps_do_not_trigger_fifth_step_bonus() -> None:
    """Five by service alone cannot override the employer's four-step record."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2014, 1, 1)),
        seniority=SeniorityFact(
            144,
            date(2026, 1, 1),
            SenioritySource.EMPLOYER_RECORDS,
            earned=EarnedIncrements(4, Decimal("37.18")),
        ),
    )
    # 37.18 attested at the as-of date; no further step or 5 bonus.
    assert amounts(result, "seniority_") == [Decimal("37.18")]
