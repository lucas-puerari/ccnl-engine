"""Approved sickness extensions are unpaid leave, not paid sick days."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CLERK = WorkerCategory.IMPIEGATO
_APPROVED = AbsenceEvent(
    date(2026, 3, 1),
    Decimal(208),
    end_date=date(2026, 3, 31),
    reason="sickness_unpaid_extension",
    working_days=26,
)


@pytest.mark.parametrize(
    ("agreement", "level", "category", "gross"),
    [
        pytest.param(
            "metalmeccanico-confimi-pmi",
            "3",
            _CLERK,
            "1969.25",
            id="metalmeccanico-confimi-pmi",
            marks=pytest.mark.census("metalmeccanico-confimi-pmi"),
        ),
        pytest.param(
            "recapito-corrispondenza-fise",
            "5",
            _CLERK,
            "1428.34",
            id="recapito-corrispondenza-fise",
            marks=pytest.mark.census("recapito-corrispondenza-fise"),
        ),
        pytest.param(
            "scuole-private-laiche-aninsei",
            "II",
            _CLERK,
            "1354.06",
            id="scuole-private-laiche-aninsei",
            marks=pytest.mark.census("scuole-private-laiche-aninsei"),
        ),
        pytest.param(
            "panificazione-artigianato-confartigianato",
            "A2",
            WorkerCategory.OPERAIO,
            "1883.17",
            id="panificazione-artigianato-confartigianato",
            marks=pytest.mark.census("panificazione-artigianato-confartigianato"),
        ),
    ],
)
def test_approved_leave_stops_pay_and_accrual(
    agreement: str, level: str, category: WorkerCategory, gross: str
) -> None:
    """The approved calendar month deducts its entire pay and does not accrue leave."""
    result = commercio_run(
        _APPROVED,
        ccnl_id=agreement,
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    assert result.period_gross == Decimal(gross)
    assert result.unpaid_absence_deduction == Decimal(gross)
    assert result.paid_gross == 0
    assert all(
        balance.accrued_twelfths == 0
        for balance in result.closing_state.accrual.leave.balances
    )
    assert not any(decision.capability == "sickness" for decision in result.decisions)


@pytest.mark.census("panificazione-assipan")
@pytest.mark.parametrize(
    ("sector", "cap_month"),
    [("artisan", 7), ("industrial", 9)],
    ids=["artisan", "industrial"],
)
def test_assipan_approved_extension(sector: str, cap_month: int) -> None:
    """The approved extension is unpaid, and its sector cap is enforced."""
    payroll = partial(
        commercio_run,
        ccnl_id="panificazione-assipan",
        level_code="II",
        category=_CLERK,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    leave = replace(_APPROVED, reason=f"sickness_unpaid_extension_{sector}")
    result = payroll(leave)
    assert result.period_gross == Decimal("2251.33")
    assert result.paid_gross == 0
    assert all(
        balance.accrued_twelfths == 0
        for balance in result.closing_state.accrual.leave.balances
    )
    with pytest.raises(InvalidInputError, match="calendar months"):
        payroll(replace(leave, end_date=date(2026, cap_month, 1)))
