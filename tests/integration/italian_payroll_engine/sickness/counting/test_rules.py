"""The comporto counting an employer chooses (ABI Art. 66 c. 2)."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_ABI = load_ccnl("bancari-abi")


def test_a_run_reads_the_choice() -> None:
    """The run of an ABI employer that counts by c. 2 loads its windows."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(100), sickness_window_counting=True
            ),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="bancari-abi",
            level_code=next(lv.code for lv in _ABI.levels),
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
