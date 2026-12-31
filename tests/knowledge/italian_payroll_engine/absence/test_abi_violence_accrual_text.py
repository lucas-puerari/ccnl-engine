"""ABI appendix 13, signed coordinated PDF pp. 409-411.

Certified gender-violence leave counts as service for the ferie,
thirteenth, TFR and company bonus. Article 63 adds a fourth month, read as
paid by the employer without expanding the statutory INPS indemnity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_five_certified_days_preserve_ferie_and_the_thirteenth() -> None:
    """Appendix 13: one March twelfth is 20/12 ferie days at 3A1.

    The five working days are 2-6 March 2026; insured leave does not
    suspend the twelfth of either the ferie or the thirteenth.
    """
    days = tuple(date(2026, 3, n) for n in range(2, 7))
    event = GenderViolenceLeaveEvent(
        days=days,
        violence_base_pay=InpsSicknessBase(Decimal("2715.28"), Decimal(0)),
    )
    plain = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    protected = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="3A1",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    plain_ferie = next(b for b in plain.leave_balances if b.bucket is LeaveBucket.FERIE)
    protected_ferie = next(
        b for b in protected.leave_balances if b.bucket is LeaveBucket.FERIE
    )
    assert plain_ferie.accrued == protected_ferie.accrued == Decimal(20) / 12
    assert (
        protected.closing_state.accrual.extra_month_windows
        == plain.closing_state.accrual.extra_month_windows
    )


def test_five_certified_days_preserve_the_ordinary_tfr_quota() -> None:
    """Appendix 13 p. 411 preserves the TFR base, not the IVS contribution.

    Art. 2120's quota is 2742.34 / 13.5 = 203.14 also on leave.
    The actual employer IVS base falls from EUR 2742 to EUR 2247:
    2247 * 0.005 = 11.24 instead of 13.71. The TFR is 191.90.
    """
    days = tuple(date(2026, 3, n) for n in range(2, 7))
    event = GenderViolenceLeaveEvent(
        days=days,
        violence_base_pay=InpsSicknessBase(Decimal("2715.28"), Decimal(0)),
    )
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert sum(
        (
            entry.amount
            for entry in result.ledger_entries
            if entry.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    ) == Decimal("191.90")
    decision = next(d for d in result.decisions if d.capability == "tfr")
    assert decision.inputs["base"] == Decimal("2742.34")
    assert decision.inputs["additional_ivs_base"] == Decimal("2247.00")


def test_hourly_protected_leave_pays_half_a_statutory_day() -> None:
    """Appendix 13 p. 410: 3.7 hours is half the normal 7.4-hour day.

    At the February monthly pay of EUR 2,715.28, the statutory daily base
    is 2,715.28 * 13 / 12 / 30 = EUR 98.05; half is EUR 49.03.
    """
    event = GenderViolenceLeaveEvent(
        hours=(LeaveHours(date(2026, 3, 9), Decimal("3.7")),),
        violence_base_pay=InpsSicknessBase(Decimal("2715.28"), Decimal(0)),
    )
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "maternity_item"
    ] == [Decimal("49.03")]


def test_fourth_month_is_paid_by_the_employer_only() -> None:
    """22 daily quotas leave gross unchanged because the employer restores them."""
    days = tuple(date(2026, 3, n) for n in range(1, 32))
    event = GenderViolenceLeaveEvent(
        days=tuple(day for day in days if day.weekday() < 5),
        days_taken_before=Decimal(90),
    )
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("2178.67")]
    assert not any(item.kind == "maternity_item" for item in result.pay_items)
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_own")
    ] == [Decimal("2178.67")]
    plain = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert result.paid_gross == plain.paid_gross


def test_hourly_fourth_month_is_paid_by_the_employer_only() -> None:
    """3.7 x (EUR 2,742.34 / 204.92) rounds to EUR 49.52 of employer pay."""
    event = GenderViolenceLeaveEvent(
        hours=(LeaveHours(date(2026, 3, 9), Decimal("3.7")),),
        days_taken_before=Decimal(90),
    )
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert not any(item.kind == "maternity_item" for item in result.pay_items)
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_own")
    ] == [Decimal("49.52")]


def test_spaced_fourth_month_extends_to_thirty_working_days() -> None:
    """A later half day still pays EUR 49.52 at 119.5; at 120 it is refused."""
    day = LeaveHours(date(2026, 3, 9), Decimal("3.7"))
    event = GenderViolenceLeaveEvent(hours=(day,), days_taken_before=Decimal("119.5"))
    result = commercio_run(
        event,
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_own")
    ] == [Decimal("49.52")]
    with pytest.raises(InvalidInputError, match="past the 90 days"):
        commercio_run(
            GenderViolenceLeaveEvent(hours=(day,), days_taken_before=Decimal(120)),
            ccnl_id="bancari-abi",
            level_code="3A1",
        )
