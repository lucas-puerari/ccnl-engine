"""Poste arts. 11, 20, 21, 54 and 69, pp. 35, 53-55, 130-131 and 142.

Art. 20: who does the work of a higher level is paid that level.  Level C on
the duties of B, September 2026: 2,082.11 - 1,957.42 = 124.69; B on those of
A2, with the indennità di funzione: 2,356.36 + 187.50 - 2,082.11 = 461.75.
Art. 11 V: the union is paid at least 1% of minimo and contingenza, 19.57.
Art. 54 II: a fine of at most "quattro ore di retribuzione", 4 x 12.5476 =
50.19; art. 54 III: four days of suspension, 4 x 75.2854 = 301.14.  Art. 69:
the premio di risultato of an agreement, 250.00, is paid as stated.  Leave
without pay from 7 to 18 September: 11 of 26 days, 828.14.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    DisciplinaryFineEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import HigherDuties
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("poste-italiane-k700")

_AGREEMENT = "poste-italiane-k700"
_DAY = date(2026, 9, 9)


@pytest.mark.parametrize(
    ("level", "higher", "extra"),
    [("C", "B", "124.69"), ("B", "A2", "461.75")],
    ids=["level-b", "quadro"],
)
def test_the_duties_of_a_higher_level(level: str, higher: str, extra: str) -> None:
    """Arts. 20 and 21 c. X: the difference of the two levels."""
    duties = (HigherDuties(level_code=higher, started_on=date(2026, 8, 1)),)
    result = run(
        "regular",
        9,
        ccnl=_AGREEMENT,
        employment={"level_code": level, "higher_duties": duties},
    )
    paid = amount(result, "allowance_HIGHER_DUTIES_2026-09-regular")
    assert paid == Decimal(extra)


def test_the_dues_of_a_union_member() -> None:
    """Art. 11 V: 1% of 1,957.42 from September 2025."""
    result = run(
        "regular",
        9,
        ccnl=_AGREEMENT,
        employment={"level_code": "C", "union_dues_from": date(2026, 1, 1)},
    )
    assert amount(result, "union_dues_2026-09-regular") == Decimal("19.57")


def test_a_fine_stops_at_four_hours() -> None:
    """Art. 54 II: 60.00 stated, 50.19 withheld."""
    result = run(
        "regular",
        9,
        ccnl=_AGREEMENT,
        events=(DisciplinaryFineEvent(_DAY, Decimal(60)),),
        employment={"level_code": "C"},
    )
    assert amount(result, "disciplinary_fine_2026-09-regular") == Decimal("50.19")


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (
            AbsenceEvent(
                date(2026, 9, 7),
                Decimal("28.8"),
                end_date=date(2026, 9, 10),
                no_pay_due=True,
                reason="disciplinary_suspension",
            ),
            "301.14",
        ),
        (
            AbsenceEvent(
                date(2026, 9, 7),
                Decimal(72),
                end_date=date(2026, 9, 18),
                no_pay_due=True,
                suspends_accrual=True,
            ),
            "828.14",
        ),
        (BonusEvent(_DAY, Decimal("250.00")), "250.00"),
    ],
    ids=["suspension", "unpaid-leave", "bonus"],
)
def test_what_the_caller_states(event: WorkEvent, paid: str) -> None:
    """Art. 54 III, arts. 35 and 65 II, art. 69."""
    result = run(
        "regular", 9, ccnl=_AGREEMENT, events=(event,), employment={"level_code": "C"}
    )
    assert amount(result, "_evt0") == Decimal(paid)
