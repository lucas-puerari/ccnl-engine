"""Who the CCNL Turismo owes the seasonal supplement, and what a run says."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.compensation.seasonal.services import seasonal_rate_issue
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, NaspiExclusion
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize("rate", ["-0.01", "1.01"])
def test_the_rate_is_a_share(rate: str) -> None:
    """From 0 to 1, both included."""
    with pytest.raises(InvalidInputError, match=r"EmployerProfile\.seasonal_rate"):
        EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(rate))
    for edge in ("0", "1"):
        profile = EmployerProfile(headcount=Headcount(20), seasonal_rate=Decimal(edge))
        assert profile.seasonal_rate == Decimal(edge)


@pytest.mark.parametrize(
    ("business", "rate", "blocks", "words"),
    [
        ("seasonal", None, True, "a seasonal business"),
        ("ordinary", None, False, "a seaside or climatic place"),
        ("seasonal", Decimal(0), False, ""),
    ],
)
def test_a_missing_territorial_rate_blocks_only_a_known_seasonal_business(
    business: str,
    rate: Decimal | None,
    *,
    blocks: bool,
    words: str,
) -> None:
    """Turismo art. 209: ordinary hotels outside resorts may not owe a supplement."""
    request = PeriodCalculationRequest(
        ccnl_id="turismo-federalberghi",
        level_code="4",
        period_id=PeriodId(2026, 6),
        payment_date=date(2026, 6, 26),
        employer=EmployerProfile(
            headcount=Headcount(20),
            options={"seasonal_business": business},
            seasonal_rate=rate,
        ),
        contract_type=FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL),
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    issue = seasonal_rate_issue(
        build_context(request, bundled_repository(), bundled_policies())
    )
    if rate is not None:
        assert issue is None
        return
    assert issue is not None
    assert issue.code == "seasonal_rate_unknown"
    assert issue.fact == "seasonal_rate"
    assert issue.blocks is blocks
    assert issue.status is (
        CalculationStatus.INCOMPLETE if blocks else CalculationStatus.PROVISIONAL
    )
    assert words in issue.message
    assert "state EmployerProfile.seasonal_rate" in issue.message
