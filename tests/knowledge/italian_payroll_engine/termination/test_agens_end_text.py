"""Railway agreement of 22 May 2025, arts. 30, 31, 33 and 54: the end of the job.

Level C2 from June 2026: 2,074.62 and 64.00 of professional pay, 2,138.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    InpsSicknessBase,
    MaternityLeaveEvent,
    NoticeIndemnityEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.agens_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
_IN, _OUT = date(2026, 8, 1), date(2026, 8, 31)
_ACCRUED = ("extra_month_", "leave_")


def _paid(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.split("_2026")[0]: str(i.amount)
        for i in result.pay_items
        if i.item_id.startswith(_ACCRUED)
    }


def test_the_days_left_at_the_end() -> None:
    """Art. 30 point 7 (p. 80) and art. 29 point 4: one twelfth.

    Hired 1 August, out on the 31st: 20 / 12 = 1.67 days at 2,138.62 / 26 = 137.09,
    and 30.4 / 12 = 2.53 hours at 2,138.62 / 160 = 33.86.  The twelfth of the
    thirteenth is 178.22.
    """
    paid = _paid(run(month=8, hired=_IN, ended=_OUT))

    assert paid["leave_ferie"] == "137.09"
    assert paid["leave_ex_festivita"] == "33.86"
    assert paid["extra_month_thirteenth"] == "178.22"


def test_a_month_of_parental_leave_keeps_the_twelfths() -> None:
    """Art. 33 point 3.5 (p. 88): the extra months and the leave are not reduced."""
    leave = ParentalLeaveEvent(
        date(2026, 8, 1),
        date(2026, 8, 31),
        date(2025, 1, 10),
        ParentalLeaveTaken(0, 0, 0),
    )

    away = run(month=8, hired=_IN, ended=_OUT, events=(leave,))

    assert _paid(away) == _paid(run(month=8, hired=_IN, ended=_OUT))


def test_the_resignation_of_a_new_parent_has_the_notice_of_a_dismissal() -> None:
    """Art. 33 point 7.6 (p. 90) and art. 54: three months at C2.

    2,138.62 x 14 / 12 x 3 = 7,485.17.
    """
    day = date(2026, 9, 30)
    period = EmploymentPeriod(
        date(2015, 1, 1),
        day,
        TerminationCause.RESIGNATION,
        None,
        naspi_case=NaspiCase.PROTECTED_MATERNITY,
    )

    result = run(
        events=(NoticeIndemnityEvent(day),), worker={"employment_period": period}
    )

    (due,) = [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
    assert due.amount == Decimal("7485.17")


def test_the_maternity_reaches_the_whole_net() -> None:
    """Art. 33 point 3.1 (p. 87): INPS advanced and the rest to the whole net.

    A month before of 1,500.00: INPS pays 1,500.00 x 14 / 12 x 80% = 1,400.00, worth
    1,400.00 / 0.9051 = 1,546.79 before the 9.49%; the company adds 2,138.62 -
    1,546.79 = 591.83.
    """
    before = InpsSicknessBase(Decimal("1500.00"), recurring_annual=Decimal(0))
    leave = MaternityLeaveEvent(
        date(2026, 9, 1), date(2026, 9, 30), maternity_base_pay=before
    )

    result = run(events=(leave,))

    paid = {i.item_id.split("_")[-1]: str(i.amount) for i in result.pay_items}
    assert paid["inps"] == "1400.00"
    assert paid["intg"] == "591.83"
