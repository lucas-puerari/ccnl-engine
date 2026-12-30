"""Art. 41, 2014 agreement, PDF p. 37: 160 hours of ferie per year.

160 / 8 = 20 days for a five-day worker. The article does not increase
this entitlement after five years: at level D, October 2026 base pay of
1,674.71 / 174 * 16 hours is 154.00 for the two spurious days.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_ferie_160_hours_at_hire_and_after_five_years() -> None:
    """The signed text promises four weeks, not a 22-day seniority tier."""
    work = load_ccnl("legno-lapidei-artigianato-confartigianato").work_rules
    assert work is not None
    assert work.leave_rules is not None
    for months in (0, 60, 120):
        assert work.leave_rules.annual_days(months, date(2026, 10, 1)) == Decimal(20)


@pytest.mark.parametrize(("chargeable", "remaining"), [(4, "16"), (5, "15")])
def test_ferie_caller_counts_holiday_outside_charged_days(
    chargeable: int, remaining: str
) -> None:
    """Art. 41 p. 37: four workdays plus 1 May consume four of 20 days.

    The event holds a caller-supplied quantity, not a calendar interval;
    supplying five instead charges the holiday as leave.
    """
    result = commercio_run(
        LeaveTakenEvent(date(2026, 4, 27), LeaveBucket.FERIE, Decimal(chargeable)),
        month=4,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
    )
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert ferie.taken == Decimal(chargeable)
    assert Decimal(20) - ferie.taken == Decimal(remaining)
