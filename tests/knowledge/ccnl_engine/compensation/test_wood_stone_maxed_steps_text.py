"""2024 signed renewal arts. 45 and 45 bis, PDF pp. 4-5."""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.seniority.earned import EarnedIncrements
from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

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
    ("hired", "maxed"),
    [(date(2014, 12, 31), True), (date(2015, 1, 1), False)],
)
def test_fifth_step_cutoff(
    subsector: str,
    level: str,
    old_step: Decimal,
    hired: date,
    maxed: bool,
) -> None:
    """Five × old step, plus 5 only for the fifth completed by 31 December."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(hired),
    )
    # Fifth step first payable in January/February 2025 uses the new
    # rate: 4 × old + (old + 5), plus 5 only if maxed at the cutoff.
    assert amounts(result, "seniority_") == [
        (
            old_step * 4 + old_step + Decimal(5) + (Decimal(5) if maxed else Decimal(0))
        ).quantize(Decimal("0.01"))
    ]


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
