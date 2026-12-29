"""2022 renewal, Art. 61, PDF p. 6: eight digital-literacy hours at work.

The right had to be exercised by 31 December 2022. Paid work-time training
is not an unpaid absence. No historical 2022 table is supplied for pricing.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent, WorkEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _run(*events: WorkEvent) -> PeriodResult:
    """Run the monthly-paid wood D illustration.

    Returns:
        The January 2026 period result.
    """
    return commercio_run(
        *events,
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def test_paid_digital_training_keeps_month_whole() -> None:
    """Art. 61: eight work-time hours cannot reduce a monthly salary.

    Illustrate the paid-time rule with the available January 2026 wood D
    table, EUR 1,639.71. An unpaid eight-hour absence instead costs
    8 x 1,639.71 / 174 = EUR 75.39. This is not a new 2026 entitlement:
    Art. 61's eight-hour allocation expired on 31 December 2022.
    """
    training = _run()
    unpaid = _run(AbsenceEvent(date(2026, 1, 15), Decimal(8), no_pay_due=True))
    assert training.unpaid_absence_deduction == Decimal(0)
    assert training.period_gross == Decimal("1639.71")
    assert unpaid.unpaid_absence_deduction == Decimal("75.39")
