"""Runs of 2026 of a worker of a private pharmacy, urban or subsidised rural."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    InailCoverage,
    NoPensionFund,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import CommissionFacts

__all__ = [
    "BOTH",
    "EMPLOYER",
    "HIRED",
    "RURAL",
    "STEPPED",
    "URBAN",
    "both",
    "pharmacist",
    "pharmacy_run",
    "total",
]

URBAN = "farmacie-private-h121"
RURAL = "farmacie-rurali-sussidiate-h121"
#: The two agreements, whose text is one: for a module of common clauses.
BOTH = [pytest.mark.census(URBAN), pytest.mark.census(RURAL)]
#: A first day with no increment in 2026 and no 24 months of service.
HIRED = date(2025, 3, 1)
#: A first day with one increment from February 2026.
STEPPED = date(2024, 1, 1)
EMPLOYER = EmployerProfile(
    headcount=Headcount(10),
    inail_rate=InailCoverage.NOT_APPLICABLE,
    provincial_pay_element=False,
)


def both(urban: str, rural: str) -> pytest.MarkDecorator:
    """Return one case for each agreement with its amount.

    Returns:
        The parametrisation of ``ccnl`` and ``amount``.
    """
    return pytest.mark.parametrize(
        ("ccnl", "amount"),
        [
            pytest.param(URBAN, Decimal(urban), marks=BOTH[0]),
            pytest.param(RURAL, Decimal(rural), marks=BOTH[1]),
        ],
        ids=["urban", "rural"],
    )


def pharmacist(ccnl: str, level: str = "4", hired: date = HIRED) -> Employment:
    """Return a permanent full-time worker of ``level``.

    Returns:
        The employment, without a pension fund.
    """
    return Employment(
        ccnl_id=ccnl,
        level_code=level,
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )


def pharmacy_run(
    worker: Employment,
    month: int,
    *events: WorkEvent,
    run: PayrollRun | None = None,
    employer: EmployerProfile = EMPLOYER,
    paid_on: date | None = None,
    commission: CommissionFacts | None = None,
) -> PeriodResult:
    """Return the run of ``month`` of 2026, the regular one by default.

    Returns:
        The period result.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(2026, month),
            payment_date=paid_on or date(2026, month, 27),
            employment=worker,
            employer=employer,
            facts=PeriodFacts(events=events, commission=commission),
            opening_state=PeriodState.zero(),
        )
    )


def total(result: PeriodResult, *parts: str) -> Decimal:
    """Return the sum of the items whose id ends or is named by ``parts``.

    Returns:
        The amount, zero without such an item.
    """
    return sum(
        (
            i.amount
            for i in result.pay_items
            if any(i.item_id.startswith(p) or i.item_id.endswith(p) for p in parts)
        ),
        Decimal(0),
    )
