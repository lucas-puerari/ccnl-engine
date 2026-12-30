"""Current university allowance and approved leave without pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_CATEGORY = WorkerCategory.IMPIEGATO


def _allowance(result: PeriodResult) -> list[Decimal]:
    return [
        item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning" and "IND_ATENEO" in item.item_id
    ]


@pytest.mark.parametrize(
    ("level", "annual_2026", "annual_2027", "monthly_2026", "monthly_2027"),
    [
        ("OPERATORE", "1646.36", "1705.76", "137.20", "142.15"),
        ("FUNZIONARIO", "3026.46", "3135.56", "252.21", "261.30"),
        ("ELEVATA_PROFESSIONALITA", "3577.20", "3706.20", "298.10", "308.85"),
    ],
)
def test_current_ateneo_allowance_by_area(
    level: str,
    annual_2026: str,
    annual_2027: str,
    monthly_2026: str,
    monthly_2027: str,
) -> None:
    """2025 B3 p. 53 and 2026 B3 p. 20: annual amounts over 12 payments.

    2027 adds 59.40, 109.10 and 129.00 respectively to 2026's
    1,646.36, 3,026.46 and 3,577.20. The superseded 2024 E2.3
    figures do not produce separate monthly earnings in 2026 or 2027.
    """
    assert Decimal(annual_2027) - Decimal(annual_2026) in {
        Decimal("59.40"),
        Decimal("109.10"),
        Decimal("129.00"),
    }
    for year, monthly in ((2026, monthly_2026), (2027, monthly_2027)):
        result = calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(year=year, month=3),
                payment_date=date(year, 3, 27),
                ccnl_id=_ID,
                level_code=level,
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )
        assert isinstance(result, PeriodResult)
        assert _allowance(result) == [Decimal(monthly)]


def test_ep_personal_excess_above_ateneo_floor() -> None:
    """2024 art. 118(2) p. 137: keep any EP4 or higher excess ad personam.

    If the university confirms a retained allowance 50.00 above the
    2026 area floor 3,577.20/12 = 298.10, total is 348.10 monthly.
    """
    plain = march_run(_ID, "ELEVATA_PROFESSIONALITA", _CATEGORY)
    excess = march_run(
        _ID,
        "ELEVATA_PROFESSIONALITA",
        _CATEGORY,
        elements=(
            IndividualElement("ep_ateneo_excess", Decimal("50.00"), extra_months=False),
        ),
    )
    assert _allowance(plain) == [Decimal("298.10")]
    assert gross_before_public_tfr(excess) - gross_before_public_tfr(plain) == Decimal(
        "50.00"
    )


@pytest.mark.parametrize("reason", ["other_employment", "spouse_abroad"])
def test_approved_unpaid_leave_deducts_ordinary_pay(reason: str) -> None:
    """2024 art. 103(2) p. 120 and 2008 art. 33(1) p. 27: no pay.

    2026 Collaboratori B2 23,399.88/12 = 1,949.99 plus Ateneo
    2,187.17/12 = 182.26, total 2,132.25; two days at 1/30
    cost 2,132.25 * 2/30 = 142.15. Approval and the daily
    quota are supplied by the caller.
    """
    leave = AbsenceEvent(
        date(2026, 3, 2),
        Decimal(2),
        hourly_rate=Decimal("71.075"),
        end_date=date(2026, 3, 3),
        no_pay_due=True,
        suspends_accrual=True,
        reason=reason,
    )
    result = march_run(_ID, "COLLABORATORE", _CATEGORY, leave)
    assert result.unpaid_absence_deduction == Decimal("142.15")
    # The paid common pay is 2,132.25 - 142.15 = 1,990.10;
    # 1,990.10 * 80% * 2.5% rounds to 39.80 off the period gross.
    assert result.period_gross == Decimal("2132.25") - Decimal("39.80")
