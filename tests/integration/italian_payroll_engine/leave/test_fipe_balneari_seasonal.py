"""Pubblici esercizi art. 114: the balneari reduction and the seasonal contracts.

Signed scan of 8 February 2018, p. 94: the reduction is 104 hours, "Per gli
Stabilimenti Balneari [...] 108 ore", the 32 hours of ex festività included
(ROL 72 or 76).  A worker hired after 1 January 2018 has the 32 hours for two
years, 36 (balneari 38) more after two years, the whole after four; c. 5
spares "i contratti a tempo determinato in aziende di stagione di cui
all'articolo 89 e [...] di cui all'articolo 90".

A full year of ROL: generalità 0, 36, 72 and balneari 0, 38, 76 at 0, 24 and
48 months of service; a seasonal or peak fixed term 72 or 76 from the hire.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveBalance


def _run_rol(contract: Permanent | FixedTerm) -> LeaveBalance:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10)),
            period_id=PeriodId(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            ccnl_id="pubblici-esercizi-fipe-angem",
            level_code="5",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 12, 1)),
            contract_type=contract,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (rol,) = [
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.ROL
    ]
    return rol


@pytest.mark.parametrize(
    ("contract", "twelfths", "exact"),
    [
        (Permanent(), "0", True),
        (FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL), "72", True),
        (FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE), "0", False),
    ],
)
def test_the_run_reads_the_cause_of_the_contract(
    contract: Permanent | FixedTerm, twelfths: str, exact: bool
) -> None:
    """A hire of December 2025: the ramp, spared for the seasonal fixed term."""
    rol = _run_rol(contract)
    assert rol.accrued_twelfths == Decimal(twelfths)
    assert rol.exact is exact
