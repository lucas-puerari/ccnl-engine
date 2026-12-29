"""Chimica: Fibre uses its own published salary tranches.

An unstated sub-sector uses the general chemical table (D1 2420.26
in September 2026). Fibre D1 instead earns 2356.26 then.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _run(subsector: str | None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50),
                second_level_premium=True,
                subsector=subsector,
            ),
            period_id=PeriodId(year=2026, month=9),
            payment_date=date(2026, 9, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="D1",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def test_the_fibre_row_of_july_2026() -> None:
    """September 2026, Fibre D1: 1998.03 + 358.23 = 2356.26."""
    assert _run("fibre").period_gross == Decimal("2356.26")


def test_no_sub_sector_is_the_general_table() -> None:
    """Unstated, the chemical table, with a notice that names the other two."""
    result = _run(None)
    assert result.period_gross == Decimal("2420.26")
    (notice,) = [i for i in result.issues if "subsector" in i.code]
    assert notice.code == "pay_table_subsector_default"
    assert "(abrasivi, fibre)" in notice.message
    assert not notice.blocks
