"""Base Art. 64, PDF p. 94: office leave preserves seniority, not ferie/13th.

Level I in January 2026 has minimum EUR 1,614.73 plus EUR 30 result
substitute. A complete unpaid month deducts EUR 1,644.73; 20 annual ferie
days lose 20/12 = 5/3 days
of accrual and the thirteenth loses 1/12 of its monthly basis.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_office_leave_has_no_pay_or_ferie_but_keeps_service() -> None:
    """The signed exclusion is specific to ferie and the 13th, not scatti."""
    event = AbsenceEvent(
        date(2026, 1, 1),
        Decimal(176),
        end_date=date(2026, 1, 31),
        reason="public_union_office",
        no_pay_due=True,
    )
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        events=(event,),
        employment={"level_code": "I"},
    )
    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert ferie.accrued == Decimal(0)
    assert result.closing_state is not None
    (thirteenth,) = result.closing_state.accrual.extra_month_windows
    assert thirteenth.matured == Decimal(0)
    assert not any(i.code == "leave_in_seniority" for i in result.issues)
    (absence,) = (d for d in result.decisions if d.capability == "absence")
    assert absence.amount == -Decimal("1644.73")
