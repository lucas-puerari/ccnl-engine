"""An Assofarm month after the training end pays the qualified worker."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Apprentice, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.pay_item.facade import BaseSalaryEarning
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def test_qualified_pay_after_communicated_end() -> None:
    """The January base rises from EUR 1,522.17 to EUR 1,652.61 (+EUR 130.44)."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        ccnl_id="farmacie-municipalizzate-assofarm",
        level_code="4",
        contract_type=Apprentice(
            37, programme_months=36, training_ends_on=date(2025, 12, 31)
        ),
        employment_period=EmploymentPeriod(started_on=date(2023, 1, 1)),
        opening_state=PeriodState.zero(),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    qualified = calculate_period(
        replace(request, contract_type=Permanent()),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert any(
        isinstance(item, BaseSalaryEarning) and item.amount == Decimal("1652.61")
        for item in result.pay_items
    )
    assert any(
        decision.reason_code == "training_completed_qualified_level"
        for decision in result.decisions
    )
    # The apprentice rates go on for twelve months (D.Lgs. 81/2015 art. 47
    # c. 7), unless the apprentice was hired from an unemployment benefit.
    assert result.contribution_breakdown != qualified.contribution_breakdown
    from_benefit = calculate_period(
        replace(
            request,
            contract_type=Apprentice(
                37,
                programme_months=36,
                training_ends_on=date(2025, 12, 31),
                hired_on_unemployment_benefit=True,
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert from_benefit.contribution_breakdown == qualified.contribution_breakdown
    with pytest.raises(MissingRequiredFactError, match="training end"):
        calculate_period(
            replace(request, contract_type=Apprentice(37, programme_months=36)),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
