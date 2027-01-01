"""The sickness of the child of a public employee is no unpaid absence."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_DAY = date(2026, 3, 2)


def test_the_paid_days_stay_beside_an_unpaid_absence() -> None:
    """Seventeen days off are 2,298.21 / 26 x 17 = 1,502.68, with or without."""
    child = AbsenceEvent(
        _DAY,
        Decimal(36),
        end_date=date(2026, 3, 6),
        working_days=5,
        reason="child_sickness",
        child_born_on=date(2025, 6, 1),
        child_paid_days_before=0,
    )
    rest = AbsenceEvent(
        date(2026, 3, 9),
        Decimal("122.4"),
        end_date=date(2026, 3, 31),
        working_days=17,
        no_pay_due=False,
        suspends_accrual=False,
    )

    result = commercio_run(
        child,
        rest,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"infermiere"}),
        month=3,
    )

    (off,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert off.amount == Decimal("1502.68")
