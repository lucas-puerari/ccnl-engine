"""Chimica: the permits paid in part and the ones without pay.

- Art. 27 B (CCNL 2018, PDF p. 83): for a relative with a handicap or a drug
  addiction, or a return home of a worker from outside Europe, without ferie
  and permits left, "le imprese provvederanno a retribuire tali permessi in
  ragione del 30% e fino ad un massimo complessivo nell'anno pari a 3 giorni".
- Renewal of 15 April 2025, p. 33: the leave for gender violence is extended
  "per ulteriori 3 mesi una volta esauriti quelli indennizzati": no pay is
  stated for them.

D1 in September 2026: eight hours are 2,420.26 x 8 / 175 = 110.64; 30% of them
33.19, so 77.45 are deducted.  Three days of pay are ten days of permit at 30%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
)
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_DAY = date(2026, 9, 9)


@pytest.mark.parametrize(
    ("reason", "amount"), [("family_need", "77.45"), (None, "110.64")]
)
def test_a_permit_for_a_family_need_is_paid_at_thirty(
    reason: str | None, amount: str
) -> None:
    """The caller states the reason, up to three days of pay a year."""
    absence = AbsenceEvent(_DAY, Decimal(8), no_pay_due=False, reason=reason)
    result = month(9, events=(absence,))

    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal(amount)
    ]


def test_the_further_months_of_the_violence_leave_have_no_pay() -> None:
    """Past the ninety days of INPS the day is an unpaid absence."""
    leave = GenderViolenceLeaveEvent(
        days=(_DAY,),
        days_taken_before=Decimal(90),
        violence_base_pay=InpsSicknessBase(Decimal("2420.26"), Decimal(0)),
    )

    with pytest.raises(InvalidInputError, match="the 0 the CCNL adds"):
        month(9, events=(leave,))
