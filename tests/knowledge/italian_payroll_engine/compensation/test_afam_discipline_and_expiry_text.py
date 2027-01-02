"""AFAM payroll checks for disciplinary settlements and fixed-term expiry."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    DocumentedRefund,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("afam-aran")


def test_technical_staff_four_hour_fine_cap() -> None:
    """Jan 2024 Art. 25(3) p. 36: (1,523.83 + 115.90) x 4 / 156 = 42.04."""
    result = commercio_run(
        DisciplinaryFineEvent(date(2026, 3, 10), Decimal(100)),
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        item.amount for item in result.pay_items if "disciplinary_fine" in item.item_id
    ] == [Decimal("42.04")]
    assert "disciplinary_fine_derived_hour" in {issue.code for issue in result.issues}


def test_reinstatement_posts_reconciled_back_pay() -> None:
    """Jan 2024 Art. 28(4) p. 43: 1,523.83 + 115.90 - 700.00 = 939.73.

    This is February's fixed salary and CIA less the reported amount already
    paid. Presence allowances and overtime are not due for that month.
    """
    event = ArrearsEvent(
        date(2026, 3, 10), Decimal("939.73"), reference_period=PeriodId(2026, 2)
    )
    result = commercio_run(
        event,
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "contract_renewal_arrears"
    ] == [Decimal("939.73")]


def test_agreed_fixed_term_expiry_pays_no_notice() -> None:
    """Feb 2005 Art. 44(3) p. 31: the 31 March agreed expiry owes zero notice."""
    end = date(2026, 3, 31)
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        contract_type=FixedTerm(term_ends_on=end),
        employment_period=EmploymentPeriod(date(2026, 1, 1), end),
    )
    assert amounts(result, "extra_month") == [Decimal("380.96")]
    assert not any(d.capability == "termination_notice" for d in result.decisions)
    assert not any(i.capability == "termination_notice" for i in result.issues)


def test_precautionary_hold_keeps_ordinary_pay() -> None:
    """Jan 2024 Art. 26(1) p. 40: pending the decision, no salary is withheld."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(6),
            hourly_rate=Decimal(0),
            suspends_accrual=False,
            no_pay_due=False,
        ),
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.unpaid_absence_deduction == 0
    assert gross_before_public_tfr(result, paid=True) == Decimal("1639.73")


def test_same_month_final_sanction_includes_paid_hold_days() -> None:
    """Jan 2024 Art. 26(2) p. 40: one hold day plus one new day makes two.

    The employer states the final two days once, in place of the paid hold.
    At six hours per day and a confirmed EUR 15 per hour, March loses EUR 180.
    """
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(12),
            hourly_rate=Decimal(15),
            end_date=date(2026, 3, 11),
            working_days=2,
            suspends_accrual=True,
            no_pay_due=True,
            reason="disciplinary_suspension",
        ),
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.unpaid_absence_deduction == Decimal(180)
    assert gross_before_public_tfr(result, paid=True) == Decimal("1459.73")


def test_recall_from_annual_leave_reimburses_approved_receipts() -> None:
    """Feb 2005 Art. 9(10) p. 9: EUR 40 + 40 travel and 60 unused leave costs."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "none",
        documented_refund=DocumentedRefund(
            "recalled_from_leave", Decimal(140), Decimal(80)
        ),
    )
    result = commercio_run(
        event,
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (refund,) = [i for i in result.pay_items if isinstance(i, TravelAllowanceItem)]
    assert refund.amount == Decimal(140)
    assert refund.exempt_amount == Decimal(80)
    assert refund.taxable_amount == Decimal(60)


def test_qualifying_overseas_iis_reduces_cash_not_pensionable_pay() -> None:
    """Feb 2005 Art. 65 minute p. 53: 1,523.83 + 115.90 - 120 = 1,519.73."""
    worker = EmploymentPeriod(date(2026, 1, 1))
    home = commercio_run(
        ccnl_id="afam-aran", level_code="OPERATORE", employment_period=worker
    )
    away = commercio_run(
        ccnl_id="afam-aran",
        level_code="OPERATORE",
        employment_period=worker,
        facts=PeriodFacts(foreign_service=True, foreign_iis_monthly=Decimal(120)),
    )
    assert gross_before_public_tfr(home) == Decimal("1639.73")
    assert gross_before_public_tfr(away) == Decimal("1519.73")
    assert away.contribution_breakdown == home.contribution_breakdown
    assert amounts(away, "tfr_") == amounts(home, "tfr_")
    assert [
        d.amount for d in away.decisions if d.reason_code == "foreign_salary_reduced"
    ] == [Decimal(120)]
