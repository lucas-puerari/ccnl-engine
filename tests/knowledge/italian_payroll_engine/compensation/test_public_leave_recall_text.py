"""Expenses of a worker of the education sector recalled from leave."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DocumentedRefund, TravelAllowanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.parametrize(
    ("agreement", "level"),
    [
        pytest.param(
            agreement, level, id=agreement, marks=pytest.mark.census(agreement)
        )
        for agreement, level in (
            ("universita-aran", "FUNZIONARIO"),
            ("universita-tecnologi-aran", "TECNOLOGO"),
            ("istruzione-ricerca-aran", "COLLABORATORE_SCOLASTICO"),
            ("enti-ricerca-aran", "VIII"),
        )
    ],
)
def test_recall_from_leave_repays_the_approved_receipts(
    agreement: str, level: str
) -> None:
    """EUR 45 + 45 of travel and 120 of holiday lost: 210 more in the pay.

    University and technologists: 2024 art. 95 c. 11, PDF p. 114.  School:
    2007 art. 13 c. 12, p. 24.  Research: 2002 art. 6 c. 11, p. 11.  The
    employer states the 90 of documented travel as exempt; the other 120 is
    taxed.  No mission allowance is added.
    """
    recall = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        True,
        "none",
        documented_refund=DocumentedRefund(
            "recalled_from_leave", Decimal(210), Decimal(90)
        ),
    )
    without, paid = (
        commercio_run(
            *events,
            ccnl_id=agreement,
            level_code=level,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
        for events in ((), (recall,))
    )
    (refund,) = [i for i in paid.pay_items if isinstance(i, TravelAllowanceItem)]
    assert (refund.amount, refund.exempt_amount, refund.taxable_amount) == (
        Decimal(210),
        Decimal(90),
        Decimal(120),
    )
    assert paid.period_gross - without.period_gross == Decimal(210)
