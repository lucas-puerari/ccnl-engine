"""Commercio Confcommercio art. 17, the leave of a victim of violence.

"Il diritto di astenersi dal lavoro [...] per un periodo massimo di 90 giorni
lavorativi", with an indemnity "corrispondente all'ultima retribuzione [...]
anticipata dal datore di lavoro e posta a conguaglio"; "a richiesta della
lavoratrice, il congedo [...] sarà prorogato per ulteriori 90 giorni con
diritto al pagamento di un'indennità pari al 100% della retribuzione
corrente" (2026 text, PDF pp. 39-40).

April 2026 has 22 days from Monday to Friday; level IV at 1,823.00 a month.
Within the first 90 days INPS bears the last pay with its ratei of the 13th
and 14th, by the calendar day: 22 x 1,823.00 x 14 / 12 / 30 = 1,559.68.  From
the 91st the employer pays the current pay, 22 x 1,823.00 / 26 = 1,542.54
(1,542.53 by its elements rounded one by one).  A day past the 180th is
beyond the leave.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import GenderViolenceLeaveEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_APRIL = tuple(day for n in range(1, 31) if (day := date(2026, 4, n)).weekday() < 5)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("before", "kind", "amount"),
    [
        (0, "maternity_item", "1559.68"),
        (90, "absence_integration_item", "1542.53"),
    ],
    ids=["first-90", "further-90"],
)
def test_the_further_ninety_days_are_paid_by_the_employer(
    before: int, kind: str, amount: str
) -> None:
    """The indemnity of INPS, then the pay of the employer."""
    result = commercio_run(
        GenderViolenceLeaveEvent(days=_APRIL, days_taken_before=Decimal(before)),
        month=4,
    )
    paid = {
        i.kind: i.amount
        for i in result.pay_items
        if "_evt0" in i.item_id and i.kind != "absence_deduction"
    }

    assert paid == {kind: Decimal(amount)}


@pytest.mark.census("commercio-confcommercio")
def test_a_day_past_the_hundred_and_eightieth_is_refused() -> None:
    """The further 90 days are the last."""
    with pytest.raises(InvalidInputError):
        commercio_run(
            GenderViolenceLeaveEvent(days=_APRIL, days_taken_before=Decimal(180)),
            month=4,
        )
