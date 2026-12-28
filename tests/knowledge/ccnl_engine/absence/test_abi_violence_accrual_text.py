"""ABI appendix 13, signed coordinated PDF pp. 409-411.

Certified gender-violence leave counts as service for the ferie,
thirteenth, TFR and company bonus. The worker receives the statutory
indemnity, not an additional employer top-up under this appendix.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import GenderViolenceLeaveEvent, InpsSicknessBase, LeaveHours
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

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
