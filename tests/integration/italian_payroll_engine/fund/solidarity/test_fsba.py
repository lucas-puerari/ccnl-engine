"""FSBA: a solidarity fund by headcount on top of the artigianato rates.

Regolamento FSBA of 11 September 2024 art. 3 (sha256
c345db470ee7a3427e302419a59ed5ce0733502b6a597c9f46fd5df37944b3db): 0.60%
of the INPS taxable pay up to 15 employees, 1.00% above, three quarters
employer and one quarter worker; art. 1 binds every artigianato employer,
so fixed-term workers are charged too.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.fund.solidarity.services import (
    EMPLOYEE_COMPONENT,
    EMPLOYER_COMPONENT,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "metalmeccanico-artigianato"


def _run(headcount: int, **kwargs: object) -> PeriodResult:
    level = load_ccnl(_CCNL).levels[0].code
    return calculate_period(
        PeriodCalculationRequest(
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_CCNL,
            level_code=level,
            employer=EmployerProfile(headcount=Headcount(headcount)),
            opening_state=PeriodState.zero(),
            tfr_treasury_fund=False,
            **kwargs,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _rates(result: PeriodResult) -> tuple[Decimal, Decimal]:
    components = {c.name: c for c in result.contribution_breakdown.components}
    return components[EMPLOYER_COMPONENT].rate, components[EMPLOYEE_COMPONENT].rate


@pytest.mark.parametrize(
    ("headcount", "employer", "employee"),
    [(15, "0.0045", "0.0015"), (16, "0.0075", "0.0025")],
)
def test_the_tier_follows_the_headcount(
    headcount: int, employer: str, employee: str
) -> None:
    """Up to 15 employees 0.60%, above 1.00%, split three quarters to one."""
    assert _rates(_run(headcount)) == (Decimal(employer), Decimal(employee))


def test_a_fixed_term_worker_is_charged() -> None:
    """Art. 1 binds the employer for every employee, fixed terms included."""
    result = _run(5, contract_type=FixedTerm())

    assert _rates(result) == (Decimal("0.0045"), Decimal("0.0015"))
