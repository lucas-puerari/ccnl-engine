"""Art. 80 wood hourly hazard must not turn a monthly worker into an hourly worker."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import HardshipWorkEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _pay(sector: str, level: str, hours: str) -> PeriodResult:
    """Pay only the caller's hazardous hours.

    Returns:
        The payslip of the requested sector.
    """
    return commercio_run(
        HardshipWorkEvent(
            date(2026, 1, 15), Decimal(hours), ("lavori_nocivi_pericolosi",)
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def test_wood_hazardous_rate_stays_sector_specific() -> None:
    """Tabular D EUR 1,639.71 / 174 * 8 * 10% gives EUR 7.54."""
    paid = _pay("legno", "D", "8")
    (decision,) = [d for d in paid.decisions if d.capability == "hardship_allowance"]
    assert decision.amount == Decimal("7.54")
    assert decision.rule.endswith(":hardship")
    assert decision.inputs["hours"] == Decimal(8)
    with pytest.raises(InvalidInputError, match="no hardship percentage"):
        _pay("lapidei", "5", "8")
