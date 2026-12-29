"""ABI signed coordinated text, arts. 60, 61, 68 and appendix 13."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    GenderViolenceLeaveEvent,
    LeaveBucket,
)
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_recall_suspends_pay_but_not_seniority() -> None:
    """Art. 68(1-2), p. 178: a recalled day has no contractual wage.

    EUR 2742.34 plus two EUR 24.77 increments yields EUR 2791.88;
    at 13/360 per day the unpaid deduction is EUR 100.82. The service
    start date remains 1 January 2020, so no seniority band is reset.
    """
    day = date(2026, 3, 10)
    event = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        no_pay_due=True,
        suspends_accrual=True,
        reason="military_recall",
    )
    result = commercio_run(event, ccnl_id="bancari-abi", level_code="3A1")
    assert amounts(result, "2026-03-regular_evt0") == [Decimal("100.82")]
    assert result.closing_state.accrual.leave.balances
    later = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=4,
        opening=result.closing_state,
    )
    assert later.period_gross == Decimal("2791.88")


def test_ex_holiday_uses_december_pay_at_february_deadline() -> None:
    """Art. 61(3), p. 156: 2025's unused 7.4h day uses December pay.

    December 3A1 is 2715.28 plus two 24.77 increments: 2764.82;
    2764.82 * 13/360 = EUR 99.84, not the higher February wage.
    """
    left = (LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("88.8"), Decimal(0)),)
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "leave_") == [Decimal("99.84")]


@pytest.mark.parametrize(
    ("level", "hired", "months", "minimum"),
    [
        ("3A1", date(2026, 6, 1), range(6, 13), Decimal(12)),
        ("3A1", date(2026, 12, 1), range(12, 13), Decimal(6)),
        ("3A1", date(2026, 12, 15), range(12, 13), Decimal(6)),
        ("3A1", date(2026, 6, 15), range(6, 13), Decimal(12)),
        ("QD3", date(2026, 6, 1), range(6, 13), Decimal(20)),
        ("QD3", date(2026, 12, 1), range(12, 13), Decimal(12)),
        ("QD3", date(2026, 12, 15), range(12, 13), Decimal(12)),
    ],
)
def test_disabled_first_year_minimum_by_hire_semester(
    level: str, hired: date, months: range, minimum: Decimal
) -> None:
    """Art. 60(2-3), pp. 153-154: first-semester minima 12/20 days.

    Second-semester minima 6/12, as a floor on the prorated first year.
    """
    opening = None
    for month in months:
        result = commercio_run(
            ccnl_id="bancari-abi",
            level_code=level,
            month=month,
            employment_period=EmploymentPeriod(hired),
            roles=frozenset({"disabled_law_68"}),
            opening=opening,
        )
        opening = result.closing_state
    balance = next(b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert balance.accrued.quantize(Decimal("0.01")) == minimum


def test_protected_violence_days_keep_ferie_and_tfr() -> None:
    """Appendix 13, p. 411: 5 protected March days preserve 20/12 days.

    For 3A1 ferie, TFR is 2742.34/13.5 minus 0.5% of the wage
    contributable after five protected days (2742.34 - 495.15): 191.90.
    The company award is supplied separately by the employer.
    """
    week = tuple(date(2026, 3, day) for day in (9, 10, 11, 12, 13))
    result = commercio_run(
        GenderViolenceLeaveEvent(week),
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    balance = next(b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert balance.accrued == Decimal(20) / 12
    tfr = sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if entry.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )
    assert tfr == Decimal("191.90")
    awarded = commercio_run(
        GenderViolenceLeaveEvent(week),
        BonusEvent(date(2026, 3, 15), Decimal(1200), kind="productivity_bonus"),
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert any(i.amount == Decimal(1200) for i in awarded.pay_items)


def test_who_carried_no_permit_needs_no_pay_of_the_year_before() -> None:
    """Hired on 15 January 2026: nothing of 2025 is priced, no pay item."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        employment_period=EmploymentPeriod(date(2026, 1, 15)),
    )
    assert amounts(result, "leave_") == []
