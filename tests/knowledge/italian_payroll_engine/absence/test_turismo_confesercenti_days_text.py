"""Turismo Confesercenti: the maternity, the daily pay and 4 November (CNEL 246905).

Art. 183 c. 1, PDF p. 134: "per un periodo di cinque mesi, ad un'integrazione
dell'indennità a carico dell'INPS [...] in modo da raggiungere complessivamente
la misura del cento per cento della retribuzione giornaliera netta".
Art. 157, p. 110: "La retribuzione giornaliera si ottiene dividendo la
retribuzione mensile per ventisei", "ivi compresi i casi di trattenuta per
assenze non retribuite".  Art. 135 c. 4, p. 97: "Al lavoratore assente nella
stessa giornata per riposo settimanale dovrà essere corrisposta una giornata di
retribuzione contrattuale".  Art. 363, p. 236: the lower national pay of the
third and fourth category beaches.

Level 4, November 2026, 1,695.69 a month:

- Maternity from 1 July to 10 December after a month paid 1,000.00: INPS
  1,000 x 14 / 12 x 80% = 933.33; over 1 less the 9.7565% of the worker,
  1,034.24; 1,695.69 - 1,034.24 = 661.45 for the whole of November, the fifth
  month (595.31 if it ended on the 150th day, the 27th).  Sunday 1 November is
  brought to a whole day (art. 134 c. 5): 65.22 - 31.11 of INPS - 22.05 of the
  top-up = 12.06, in all 673.51.  December has the INPS indemnity and 8 December.
- A day of unpaid absence, and 4 November on the weekly rest day (Wednesday):
  1,695.69 / 26 = 65.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    MaternityLeaveEvent,
)
from italian_payroll_engine.inputs import Weekday, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("turismo-confesercenti")

_DAY = Decimal("65.22")


def _maternity(month: int) -> dict[str, Decimal]:
    leave = MaternityLeaveEvent(
        date(2026, 7, 1),
        date(2026, 12, 10),
        maternity_base_pay=InpsSicknessBase(Decimal(1000), Decimal(0)),
    )
    result = run(
        "regular",
        month,
        ccnl="turismo-confesercenti",
        events=(leave,),
        employment={"category": WorkerCategory.IMPIEGATO},
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def test_the_maternity_is_topped_up_for_five_months() -> None:
    """November to its last day; in the sixth month the holiday alone."""
    assert _maternity(11)["intg"] == Decimal("673.51")
    assert _maternity(12)["intg"] == Decimal("34.11")


def test_a_day_of_unpaid_absence_is_a_twenty_sixth() -> None:
    """Art. 157: the month over 26."""
    result = run(
        "regular",
        11,
        ccnl="turismo-confesercenti",
        events=(AbsenceEvent(date(2026, 11, 10), Decimal(8), working_days=1),),
    )
    assert abs(amount(result, "_evt0")) == _DAY


def test_the_fourth_of_november_on_the_rest_day_pays_a_day() -> None:
    """Art. 135 c. 4: a worker who rests on Wednesday."""
    result = run(
        "regular", 11, ccnl="turismo-confesercenti", weekly_rest_day=Weekday.WEDNESDAY
    )
    paid = [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]
    assert paid == [_DAY]


def test_a_third_category_beach_pays_the_lower_table() -> None:
    """Art. 363: 1,689.33 in place of 1,692.69 at level 4."""
    paid = [
        next(
            i.amount
            for i in run(
                "regular",
                11,
                ccnl="turismo-confesercenti",
                employer={"subsector": subsector},
            ).pay_items
            if i.kind == "base_salary_earning"
        )
        for subsector in (
            "stabilimenti_balneari",
            "stabilimenti_balneari_terza_quarta_categoria",
        )
    ]
    assert paid == [Decimal("1692.69"), Decimal("1689.33")]
