"""2022 renewal Art. 12 PDF p. 6: signed delegation, January base.

Wood D in January 2026 has EUR 1,639.71 base (2024 tables p. 4):
1% is EUR 16.40 after cent rounding. The delegation supplies this amount.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _run(delegated: bool, amount: Decimal | None = None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
            period_id=PeriodId(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="D",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            union_dues_from=date(2026, 1, 1) if delegated else None,
            union_dues_amount=amount,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _deduction(result: PeriodResult) -> Decimal:
    return sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if entry.source_item_id.startswith("union_dues_")
        ),
        Decimal(0),
    )


def test_signed_delegation_withholds_the_stated_january_amount() -> None:
    """One percent of EUR 1,639.71 is EUR 16.40; no delegation means zero."""
    plain = _run(False)
    signed = _run(True, Decimal("16.40"))
    assert _deduction(plain) == Decimal(0)
    assert _deduction(signed) == Decimal("16.40")
    assert signed.period_gross == plain.period_gross
    assert signed.period_net == plain.period_net - Decimal("16.40")


def test_unknown_delegation_amount_blocks_withholding() -> None:
    """An unstated signed amount must not be silently invented."""
    signed = _run(True)
    assert _deduction(signed) == Decimal(0)
    assert any(
        issue.code == "union_dues_amount_unknown" and issue.blocks
        for issue in signed.issues
    )
