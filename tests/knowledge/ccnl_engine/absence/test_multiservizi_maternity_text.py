"""Multiservizi ANIP art. 52 (CCNL of 8 June 2021, PDF p. 66): the maternity.

"Per le lavoratrici con mansioni impiegatizie [...] corresponsione della
retribuzione intera per i primi 4 mesi di assenza e di quanto previsto dalla
normativa di legge [...] nel mese successivo".  The first comma leaves the
other workers to the law.  Art. 10, Quadri, point 7 (p. 23) sends the quadri
to the rules of the impiegati.

Level 4, 1,442.86 a month, leave from 10 January to 10 June 2026.  The INPS
pays 80% of 1,442.86 / 30 x 14 / 12, 44.89 a day:

- March, 31 days: 1,391.56, the top-up is 51.30;
- May: the four months end on the 9th, 51.30 x 9 / 31 = 14.89;
- June: the INPS indemnity alone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.turismo_cases import run

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("multiservizi-anip")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _month(
    month: int, category: WorkerCategory | None, level: str = "4"
) -> PeriodResult:
    return run(
        "regular",
        month,
        ccnl="multiservizi-anip",
        events=(MaternityLeaveEvent(date(2026, 1, 10), date(2026, 6, 10)),),
        employment={"category": category, "level_code": level},
    )


def _paid(result: PeriodResult, line: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith(f"_{line}")]


@pytest.mark.parametrize(
    ("month", "category", "level", "top_up"),
    [
        (3, _I, "4", ["51.30"]),
        (5, _I, "4", ["14.89"]),
        (6, _I, "4", []),
        (3, _O, "4", []),
        (3, None, "Q", ["76.12"]),
    ],
    ids=[
        "impiegata-march",
        "impiegata-fifth-month",
        "impiegata-june",
        "operaia",
        "quadro",
    ],
)
def test_the_top_up_of_each_category(
    month: int, category: WorkerCategory | None, level: str, top_up: list[str]
) -> None:
    """Four months for the impiegata and the quadro, nothing for the operaia."""
    paid = _paid(_month(month, category, level), "intg")
    assert paid == [Decimal(amount) for amount in top_up]


def test_the_operaia_has_the_indemnity_of_the_law() -> None:
    """March: 80% of the pay, 44.8890 x 31 = 1,391.56."""
    assert _paid(_month(3, _O), "inps") == [Decimal("1391.56")]


def test_a_run_without_the_category_asks_for_it() -> None:
    """Level 4 has impiegati and operai: no top-up, and the run names the fact."""
    result = _month(3, None)
    (asked,) = (i for i in result.issues if i.code == "maternity_category_unknown")
    assert asked.fact == "category"
    assert _paid(result, "intg") == []
