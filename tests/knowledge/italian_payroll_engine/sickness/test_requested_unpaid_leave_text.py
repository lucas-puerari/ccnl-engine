"""Approved sickness extensions are unpaid leave, not paid sick days."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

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
