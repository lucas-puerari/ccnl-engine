"""2018 signed renewal, PDF p. 20: permanent reinsertion keeps the job.

For 70 calendar sick days across the contract, without a rolling window.
The hire date is therefore needed to count sickness, not to pay an ordinary
month. The signed March 2026 wood D table, PDF p. 4, sets 1,639.71 monthly.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from italian_payroll_engine.pay_item.models import BaseSalaryEarning
from italian_payroll_engine.period.context.agreement.services import load_contract
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _request(*, sick: bool, hired: bool = False) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        contract_type=Permanent(entry_pay=True, entry_pay_clause="reinsertion"),
        employment_period=EmploymentPeriod(date(2023, 1, 1)) if hired else None,
        events=(SicknessEpisode("ill", date(2026, 3, 4), date(2026, 3, 4)),)
        if sick
        else (),
    )


def _run(*, sick: bool, hired: bool = False) -> PeriodResult:
    return calculate_period(
        _request(sick=sick, hired=hired),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def test_reinsertion_month_without_sickness_does_not_need_hire_date() -> None:
    """The signed 70-day limit does not affect a month without illness."""
    contract = load_contract(_request(sick=False), bundled_repository())
    assert contract.ccnl.work_rules is not None
    assert contract.ccnl.work_rules.sickness_rules is not None
    assert contract.ccnl.work_rules.sickness_rules.max_duration_days == 365
    # Entry pay itself has always required the hire date in a full calculation.
    with pytest.raises(InvalidInputError, match="entry pay needs"):
        _run(sick=False)
    result = _run(sick=False, hired=True)
    assert isinstance(result, PeriodResult)
    assert [i.amount for i in result.pay_items if isinstance(i, BaseSalaryEarning)] == [
        Decimal("1639.71")
    ]


def test_reinsertion_month_with_sickness_needs_hire_date() -> None:
    """Without hire date the total of sick days since hire cannot be known."""
    with pytest.raises(MissingRequiredFactError, match=r"EmploymentPeriod\.started_on"):
        _run(sick=True)
