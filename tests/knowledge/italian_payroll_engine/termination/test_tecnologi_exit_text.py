"""Technologist thirteenth and single end-of-service accrual."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PublicEndOfService,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")
_ID = "universita-tecnologi-aran"


def test_thirteenth_is_the_technologist_tabular_month() -> None:
    """Sequence table A p. 9; 2026 art. 8/B2 pp. 9/22.

    34,537.80 / 12 = EUR 2,878.15 in March 2026, also the full
    thirteenth after twelve qualifying months, not the area table.
    """
    result = commercio_run(
        run=PayrollRun.thirteenth(2026, 12),
        month=12,
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert [
        i.amount
        for i in result.pay_items
        if i.item_id == "base_salary_2026-12-thirteenth"
    ] == [Decimal("2878.15")]


def test_probation_exit_keeps_accrued_thirteenth() -> None:
    """2008 art. 20(9) p. 17: March rateo 2,878.15 / 12 = 239.85.

    Exit after an actual March month during probation preserves this rateo.
    """
    end = date(2026, 3, 31)
    result = commercio_run(
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1), end, TerminationCause.RESIGNATION, probation_until=end
        ),
    )
    assert [
        i.amount for i in result.pay_items if "extra_month_thirteenth" in i.item_id
    ] == [Decimal("239.85")]


def test_2026_increase_enters_notice_at_exit() -> None:
    """2026 art. 9(2) p. 10: only increases accrued by exit enter notice.

    At 31 March, the first band is EUR 2,878.15 including B1's EUR
    128.15. Two months' dismissal notice plus two thirteenth ratei:
    2 x 2,878.15 + 2 x 2,878.15/12 = EUR 6,235.99.
    No 2027 increase or university-area allowance enters this amount.
    """
    end = date(2026, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), end, TerminationCause.DISMISSAL, just_cause=False
        ),
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("6235.99")
    ]


def test_public_tfr_inps_not_paid_again_at_exit() -> None:
    """2026 art. 9(2) p. 10: public TFR at INPS is not extra cash pay.

    First band EUR 2,878.15 is the current salary at 31 March; three
    thirteenth ratei total EUR 719.54. The TFR remains with INPS, so
    no cash TFR is added by the employer on top of current pay.
    """
    end = date(2026, 3, 31)
    result = commercio_run(
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), end, TerminationCause.RESIGNATION
        ),
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary_")
    ] == [Decimal("2878.15")]
    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("extra_month_thirteenth")
    ] == [Decimal("719.54")]
    assert [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")] == [
        Decimal(0)
    ]
