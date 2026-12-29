"""Family rehabilitation leave under the signed 2023 renewal, PDF p. 26."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_family_rehabilitation_month_is_unpaid_but_keeps_deferred_accrual() -> None:
    """2023 p. 26: unpaid, up to three months, silent on deferred accrual.

    DECLARED READING: credit deferred months in the worker's favour.
    Level 4 April 2026: EUR 1,468.88 salary lost, two deferred
    twelfths retained: 2 * 1,468.88 / 12 = EUR 244.81 in total.
    """
    fields: dict[str, object] = {
        "ccnl_id": "vigilanza-privata-assiv",
        "level_code": "4",
        "category": WorkerCategory.OPERAIO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "month": 4,
    }
    absent = commercio_run(
        AbsenceEvent(
            date(2026, 4, 1),
            Decimal(176),
            end_date=date(2026, 4, 30),
            working_days=22,
            no_pay_due=True,
            suspends_accrual=False,
            reason="family_rehabilitation_leave",
        ),
        **fields,  # type: ignore[arg-type]
    )
    regular = commercio_run(**fields)  # type: ignore[arg-type]
    assert absent.unpaid_absence_deduction == Decimal("1468.88")
    assert [x.months for x in absent.extra_months] == [
        x.months for x in regular.extra_months
    ]
