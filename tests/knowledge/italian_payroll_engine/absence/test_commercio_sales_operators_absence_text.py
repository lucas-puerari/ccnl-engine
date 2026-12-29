"""Commercio, operatori di vendita: protocol 1, arts. 7 and 22 (2026 text).

Art. 7 (PDF pp. 494-495): an unjustified absence of up to three days takes
the "trattenuta della retribuzione giornaliera di fatto"; art. 22 point 4
(PDF p. 504): "sospensione dalla retribuzione e dal servizio per un
massimo di giorni dieci".  The nota a verbale of the protocol reads the
"retribuzione di fatto" of the CCNL on the fisso of the operatore, and the
quota giornaliera of art. 214 divides the month by 26.

January 2026: OV1 fisso 1,187.00, contingenza 530.04 and third element
2.07, 1,719.11 a month, a day 1,719.11 / 26 = 66.12, ten days 661.20; OV2
994.96 + 526.11 + 2.07 = 1,523.14, a day 58.58, ten days 585.82.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level_code", "days", "amount"),
    [
        ("OV1", 1, "66.12"),
        ("OV1", 10, "661.20"),
        ("OV2", 1, "58.58"),
        ("OV2", 10, "585.82"),
    ],
)
def test_the_days_of_absence_and_suspension(
    level_code: str, days: int, amount: str
) -> None:
    """Art. 7 a) and art. 22 point 4: one 26th of the month a working day."""
    event = AbsenceEvent(
        date(2026, 1, 12),
        Decimal(8 * days),
        end_date=date(2026, 1, 11 + days + days // 6),  # Sunday 18 is not one
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
    )
    result = regular_period(level_code=level_code, events=(event,))
    (decision,) = (d for d in result.decisions if d.capability == "absence")

    assert decision.amount == -Decimal(amount)
