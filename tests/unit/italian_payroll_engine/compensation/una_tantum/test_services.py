"""A contractual arrears decision distinguishes a nil installment from missing facts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.una_tantum.services import una_tantum_decisions
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

_PROPERTY = "agenti-immobiliari-fiaip"
_OLD = date(2023, 3, 1)


@pytest.mark.parametrize(
    ("month", "hire", "amount", "reason", "status"),
    [
        (4, _OLD, "0", None, CalculationStatus.FINAL),
        (5, _OLD, "100", "contractual_una_tantum", CalculationStatus.FINAL),
        (
            5,
            date(2024, 10, 1),
            "43.75",
            "contractual_una_tantum",
            CalculationStatus.FINAL,
        ),
        (5, date(2025, 6, 1), "0", "una_tantum_not_owed", CalculationStatus.FINAL),
        (
            5,
            None,
            "0",
            "una_tantum_employment_period_missing",
            CalculationStatus.INCOMPLETE,
        ),
        (6, _OLD, "0", None, CalculationStatus.FINAL),
    ],
)
def test_fiaip_may_installment_traces_the_months_of_service(
    month: int,
    hire: date | None,
    amount: str,
    reason: str | None,
    status: CalculationStatus,
) -> None:
    """May 2026 pays level IV €100 for 16 months; Oct 2024-Apr 2025 is 7/16."""
    request = PeriodCalculationRequest(
        ccnl_id=_PROPERTY,
        level_code="IV",
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=None if hire is None else EmploymentPeriod(hire),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    decisions = una_tantum_decisions(ctx)
    if reason is None:
        assert decisions == ()
        return
    (decision,) = decisions
    assert decision.capability == "una_tantum"
    assert decision.status is status
    assert decision.reason_code == reason
    assert decision.amount == Decimal(amount)
    assert decision.rule.endswith(":parameters.una_tantum[UT_2025]")
    assert decision.rule_version == "2026.2"
    assert decision.inputs == {"una_tantum": "UT_2025"}
    assert decision.source is not None


@pytest.mark.parametrize(
    ("slug", "level", "month", "lost", "reason", "amount"),
    [
        ("autostrade-trafori", "C", 7, Decimal(0), "una_tantum_subsector_missing", "0"),
        (
            "pulizia-artigianato-confartigianato",
            "5",
            2,
            None,
            "una_tantum_reduced_months_missing",
            "0",
        ),
        (
            "pulizia-artigianato-confartigianato",
            "5",
            2,
            Decimal(0),
            "contractual_una_tantum",
            "52.00",
        ),
    ],
)
def test_unstated_section_or_lost_months_are_distinct_from_final_entitlement(
    slug: str,
    level: str,
    month: int,
    lost: Decimal | None,
    reason: str,
    amount: str,
) -> None:
    """Autostrade varies by section; Pulizia level 5 pays €52 when no month was lost."""
    request = PeriodCalculationRequest(
        ccnl_id=slug,
        level_code=level,
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(2024, 1, 1)),
        una_tantum_reduced_months=lost,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    (decision,) = una_tantum_decisions(ctx)
    assert decision.reason_code == reason
    assert decision.status is (
        CalculationStatus.FINAL
        if reason == "contractual_una_tantum"
        else CalculationStatus.INCOMPLETE
    )
    assert decision.amount == Decimal(amount)
    assert decision.inputs == {"una_tantum": "UT_2026"}
