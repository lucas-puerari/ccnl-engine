"""An Assofarm month after the training end pays the qualified worker."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollEngine, PayrollRun, PeriodInput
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


def test_a_dated_balance_still_splits_the_last_training_month() -> None:
    """The last 13 payable days of training and 14 qualified days share January."""
    hired = date(2023, 1, 16)
    contract = Apprentice(
        0, months_as_of=hired, suspension_days=(), hired_on_unemployment_benefit=False
    )
    employment = Employment(
        ccnl_id="farmacie-municipalizzate-assofarm",
        level_code="4",
        contract_type=contract,
        employment_period=EmploymentPeriod(hired),
    )
    engine = PayrollEngine.bundled()
    january = PeriodInput(
        run=PayrollRun.regular(2026, 1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=EmployerProfile(headcount=Headcount(50)),
    )
    february = replace(
        january, run=PayrollRun.regular(2026, 2), payment_date=date(2026, 2, 27)
    )

    # 1,522.17 x 13/27 = 732.90 and 1,652.61 x 14/27 = 856.91.
    assert engine.calculate_period(january).period_gross == Decimal("1589.81")
    assert engine.calculate_period(february).period_gross == Decimal("1652.61")
