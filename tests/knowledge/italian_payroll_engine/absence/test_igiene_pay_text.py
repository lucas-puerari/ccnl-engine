"""Servizi Ambientali signed text, Art. 28 p. 85 and Art. 44 pp. 117-118."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.igiene_cases import (
    HIRED_2014,
    payslip,
    worker,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "igiene-ambientale-utilitalia"
pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")


def test_ordinary_hour() -> None:
    """One ordinary unpaid hour at €2,316.73 / 169 costs €13.71."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="B2",
        month=7,
        events=(AbsenceEvent(date(2026, 7, 7), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("13.71")


def test_injury_insurer_share_is_advanced() -> None:
    """For €2,316.73 + €10.33 + €50, 3 /26 quotas are €274.28 gross.

    INAIL: €2,377.06 / 169 x 40 / 6 x 14 / 12 x 60% = €65.64.
    Top-up: €2,377.06 / 26 less €65.64 grossed up at 9.42% = €18.96.
    """
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="B2",
        month=7,
        events=(WorkInjuryEvent(date(2026, 7, 6), date(2026, 7, 10)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert "indemnity_paid_by_insurer" not in decision.inputs
    assert decision.inputs["indemnity"] == Decimal("65.64")
    assert decision.inputs["carenza"] == Decimal("274.28")
    assert decision.inputs["integration"] == Decimal("18.96")
    assert decision.amount == Decimal("358.88")


def test_fixed_term_injury_stops_at_expiry() -> None:
    """Art. 11 c. 16: only 10 July has an insured day during the contract."""
    hired = date(2026, 1, 1)
    expiry = date(2026, 7, 10)
    result = regular_period(
        month=7,
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="B2",
            contract_type=FixedTerm(renewals=0),
            employment_period=EmploymentPeriod(hired, expiry),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        events=(WorkInjuryEvent(date(2026, 7, 6), date(2026, 7, 17)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["last_day"] == expiry.isoformat()
    assert decision.inputs["indemnity"] == Decimal("65.64")
    assert decision.inputs["integration"] == Decimal("18.96")


@pytest.mark.parametrize(
    ("week", "hired", "days"),
    [
        (6, HIRED_2014, 26),
        (5, HIRED_2014, 22),
        (None, HIRED_2014, 22),
        (6, date(2026, 9, 16), 26),
        (5, date(2026, 9, 17), 0),
    ],
    ids=["six_days", "five_days", "unstated", "from_the_16th", "from_the_17th"],
)
def test_the_days_of_leave(week: int | None, hired: date, days: int) -> None:
    """Art. 23 cc. 2, 3 and 8, p. 87: 26 or 22 days, fifteen days make a month."""
    employment = worker(hired=hired, full_time_week_days=week)
    balances = payslip(9, employment).leave_balances
    (leave,) = [b for b in balances if b.bucket is LeaveBucket.FERIE]
    assert round(leave.accrued * 12, 6) == days
