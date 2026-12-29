"""Terziario Confesercenti, text of 27 February 2026: arts. 17, 201 and 204.

Art. 17 (p. 27): after the 90 days INPS bears "il congedo [...] sarà
prorogato per ulteriori 90 giorni con diritto al pagamento di un'indennità
pari al 100% della retribuzione corrente".

Art. 201 (p. 141): the indemnity of the maternity "verrà integrata dal datore
di lavoro in modo da raggiungere 100% della retribuzione mensile netta".

Art. 204 (p. 145): "per le festività cadenti nel periodo di assenza
obbligatoria e facoltativa, la lavoratrice ha diritto a un'indennità
integrativa di quella a carico dell'INPS [...] in modo da raggiungere
complessivamente il 100% (cento per cento) della quota giornaliera della
retribuzione di fatto".

Level IV at 1,823.00 a month in 2026: paga base 1,257.46, contingenza 524.22 and
two scatti 41.32, each rounded to the cent on its own.

- April has 22 days from Monday to Friday.  The first 90 days are the last pay
  with its ratei of the 13th and 14th, by the calendar day: 22 x 1,823.00 x
  14 / 12 / 30 = 1,559.68.  From the 91st the employer pays the current pay,
  22 / 26 of it: 1,064.00 + 443.57 + 34.96 = 1,542.53.
- 2 June, a Tuesday: the quota is 48.36 + 20.16 + 1.59 = 70.11.
  In the maternity INPS pays 1,701.47 for the 30 days, 56.72 a day, already
  above the net pay: no ordinary top-up, and 70.11 - 56.72 = 13.39 for the
  holiday.  In the optional leave INPS pays 638.05, 21.27 a day: 48.84.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CCNL = "terziario-confesercenti"
_APRIL = tuple(day for n in range(1, 31) if (day := date(2026, 4, n)).weekday() < 5)
_MATERNITY = MaternityLeaveEvent(date(2026, 4, 1), date(2026, 8, 31))
_PARENTAL = ParentalLeaveEvent(
    date(2026, 6, 1),
    date(2026, 6, 30),
    date(2025, 6, 1),
    ParentalLeaveTaken(90, 0, 0),
)


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("before", "kind", "amount"),
    [
        (0, "maternity_item", "1559.68"),
        (90, "absence_integration_item", "1542.53"),
    ],
    ids=["first-90", "further-90"],
)
def test_the_further_ninety_days_of_art_17(before: int, kind: str, amount: str) -> None:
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


@pytest.mark.census("terziario-confesercenti")
def test_a_day_past_the_hundred_and_eightieth_is_refused() -> None:
    """The further 90 days are the last."""
    with pytest.raises(InvalidInputError):
        commercio_run(
            GenderViolenceLeaveEvent(days=_APRIL, days_taken_before=Decimal(180)),
            month=4,
            ccnl_id=_CCNL,
            level_code="IV",
        )


@pytest.mark.census("terziario-confesercenti")
def test_the_maternity_top_up_of_art_201() -> None:
    """100% of the net pay for the five months of the compulsory leave."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.insured_absence is not None
    maternity = work.insured_absence.maternity

    assert maternity is not None
    assert maternity.integration_rate == Decimal(1)
    assert maternity.net_basis is True
    assert maternity.integration_months == 5
    assert maternity.integration_days is None


@pytest.mark.census("terziario-confesercenti")
def test_the_last_month_of_the_five() -> None:
    """Leave from 10 January to 10 June 2026: nine paid days, 15.44.

    The five calendar months end on 9 June; 150 days ended on 8 June, a day of
    pay less.
    """
    result = commercio_run(
        MaternityLeaveEvent(date(2026, 1, 10), date(2026, 6, 10)),
        month=6,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    employer = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]

    assert employer == [Decimal("15.44")]


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("leave", "top_up"),
    [(_MATERNITY, "13.39"), (_PARENTAL, "48.84")],
    ids=["compulsory", "optional"],
)
def test_the_holidays_of_art_204(
    leave: MaternityLeaveEvent | ParentalLeaveEvent, top_up: str
) -> None:
    """The holiday reaches the whole daily quota, INPS included."""
    result = commercio_run(
        leave,
        month=6,
        ccnl_id=_CCNL,
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
    )
    employer = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]

    assert employer == [Decimal(top_up)]
