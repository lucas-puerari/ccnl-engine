"""2014 arts. 85 p. 68, 89 p. 70 and 97 p. 73.

Wood impiegati may be suspended unpaid up to five days; wood operai and
stone employees up to three. The employer states the disciplinary decision
and its days. For a day the declared worker-favourable deduction is /26:
wood D EUR 1,639.71 / 26 times three = EUR 189.20, five = EUR 315.33;
stone 5 EUR 1,718.71 / 26 times three = EUR 198.31.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("sector", "level", "category", "days", "deduction"),
    [
        ("legno", "D", WorkerCategory.OPERAIO, 3, "189.20"),
        ("legno", "D", WorkerCategory.IMPIEGATO, 5, "315.33"),
        ("lapidei", "5", WorkerCategory.OPERAIO, 3, "198.31"),
    ],
)
def test_disciplinary_suspension_withholds_only_the_authorised_days(
    sector: str,
    level: str,
    category: WorkerCategory,
    days: int,
    deduction: str,
) -> None:
    """The signed suspension is an unpaid absence, not a second fine."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 1, 12),
            Decimal(8 * days),
            end_date=date(2026, 1, 12) + timedelta(days=days - 1),
            working_days=days,
            reason="disciplinary_suspension",
            no_pay_due=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal(deduction)


@pytest.mark.parametrize(
    ("sector", "level", "category"),
    [
        ("lapidei", "5", WorkerCategory.OPERAIO),
        ("legno", "D", WorkerCategory.IMPIEGATO),
    ],
)
def test_no_declared_disciplinary_suspension_withholds_nothing(
    sector: str, level: str, category: WorkerCategory
) -> None:
    """Arts. 97 and 85: absent an authorised event pay stays intact."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal(0)
