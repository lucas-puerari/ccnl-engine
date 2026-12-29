"""DMO arts. 15 bis and 180: the leave of the victims of violence, the maternity.

Testo Unico of 29 September 2025.  Art. 15 bis c. 6 (PDF p. 15): after the 90 days
INPS bears, the leave "sarà prorogato per ulteriori 90 giorni con diritto di
pagamento di un'indennità pari al 100% della retribuzione corrente". Art. 180 (p.
54): the compulsory leave counts for the seniority, the ferie, the extra months and,
"con decorrenza dal 1° novembre 2025", the permits.

Level IV at 1,823.00 a month: paga base 1,257.46, contingenza 524.22 and two scatti
41.32.  April has 22 days from Monday to Friday.  The first 90 days are the last pay
with its ratei of the 13th and 14th, by the calendar day: 22 x 1,823.00 x 14 / 12 /
30 = 1,559.68.  From the 91st the employer pays the current pay, 22 / 26 of it:
1,064.00 + 443.57 + 34.96 = 1,542.53.  A month of maternity accrues a twelfth of 26
days, 72 and 32 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "dmo-federdistribuzione"
_APRIL = tuple(day for n in range(1, 31) if (day := date(2026, 4, n)).weekday() < 5)
_MATERNITY = MaternityLeaveEvent(date(2026, 4, 1), date(2026, 8, 31))


@pytest.mark.census("dmo-federdistribuzione")
@pytest.mark.parametrize(
    ("before", "kind", "amount"),
    [
        (0, "maternity_item", "1559.68"),
        (90, "absence_integration_item", "1542.53"),
    ],
    ids=["first-90", "further-90"],
)
def test_the_further_ninety_days(before: int, kind: str, amount: str) -> None:
    """The indemnity of INPS, then the pay of the employer."""
    result = commercio_run(
        GenderViolenceLeaveEvent(days=_APRIL, days_taken_before=Decimal(before)),
        month=4,
        ccnl_id=_CCNL,
        level_code="IV",
    )
    paid = {
        i.kind: i.amount
        for i in result.pay_items
        if "_evt0" in i.item_id and i.kind != "absence_deduction"
    }

    assert paid == {kind: Decimal(amount)}


@pytest.mark.census("dmo-federdistribuzione")
def test_a_day_past_the_hundred_and_eightieth_is_refused() -> None:
    """The further 90 days are the last."""
    with pytest.raises(InvalidInputError):
        commercio_run(
            GenderViolenceLeaveEvent(days=_APRIL, days_taken_before=Decimal(180)),
            month=4,
            ccnl_id=_CCNL,
            level_code="IV",
        )


@pytest.mark.census("dmo-federdistribuzione")
def test_a_month_of_maternity_accrues_like_a_month_of_work() -> None:
    """Ferie, permits and the hours of the abolished holidays."""
    result = commercio_run(
        _MATERNITY,
        month=6,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )

    assert [round(b.accrued * 12, 6) for b in result.leave_balances] == [26, 72, 32]
