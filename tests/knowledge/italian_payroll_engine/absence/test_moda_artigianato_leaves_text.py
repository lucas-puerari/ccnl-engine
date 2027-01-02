"""Area Tessile/Moda, Chimica/Ceramica artigianato: marriage and violence leaves.

Signed text of 16 July 2024 (PDF a42631366ff4):

- art. 64 (p. 86): the pay runs on, "comprensivo dell'assegno Inps" of the operai;
- art. 84 bis (pp. 111-112): after the 90 days of the law a month "retribuito con
  un'indennità pari al 60% della retribuzione tabellare", with no effect on the
  other institutes.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    InsuredPermitKind,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _pay(
    subsector: str | None, month: int, category: WorkerCategory, *events: WorkEvent
) -> PeriodResult:
    return run(
        "regular",
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        events=events,
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": category,
        },
        employer={"subsector": subsector},
    )


def _items(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.rsplit("_", 1)[-1]: str(i.amount)
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("subsector", "category", "days", "inps"),
    [
        (None, WorkerCategory.OPERAIO, 15, "417.59"),  # 1,551.03 x 7 / 26
        ("ceramica", WorkerCategory.OPERAIO, 16, "436.62"),  # 1,621.73 x 7 / 26
        (None, WorkerCategory.IMPIEGATO, 15, None),
    ],
)
def test_the_marriage_leave_keeps_the_month(
    subsector: str | None, category: WorkerCategory, days: int, inps: str | None
) -> None:
    """From 7 September 2026: the seven days of INPS are inside the pay."""
    leave = DisabilityPermitEvent(
        tuple(date(2026, 9, 7 + n) for n in range(days)),
        kind=InsuredPermitKind.MARRIAGE,
    )
    paid = _pay(subsector, 9, category, leave)
    found = _items(paid)
    assert found == ({"abs": inps, "inps": inps} if inps else {})
    ordinary = _pay(subsector, 9, category).period_gross
    assert paid.period_gross - Decimal(inps or 0) == ordinary


@pytest.mark.parametrize(
    ("subsector", "paid"),
    [(None, "963.62"), ("ceramica", "1008.48")],  # 1,606.03 and 1,680.80 x 60%
)
def test_the_month_after_the_ninety_days(subsector: str | None, paid: str) -> None:
    """The whole of October 2026; a day of November is of the unpaid leave."""
    october = tuple(
        day for n in range(1, 32) if (day := date(2026, 10, n)).weekday() < 5
    )

    def leave(month: int, *more: date) -> PeriodResult:
        event = GenderViolenceLeaveEvent(
            days=(*october, *more), days_taken_before=Decimal(90)
        )
        return _pay(subsector, month, WorkerCategory.IMPIEGATO, event)

    assert _items(leave(10))["own"] == paid
    with pytest.raises(InvalidInputError, match="no one pays it"):
        leave(11, date(2026, 11, 2))
