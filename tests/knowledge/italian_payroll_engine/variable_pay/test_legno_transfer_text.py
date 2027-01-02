"""Legno arredamento: what a transfer with a change of home pays.

CCNL of 2010.  Art. 71 (PDF pp. 109-110), operai: "17/30 di retribuzione base
(minimo tabellare e contingenza) se celibe e 34/30 di retribuzione base se con
familiari viventi a carico".  Art. 106 (p. 133), impiegati: "una mensilità di
normale retribuzione" with a family, "mezza mensilità" without, and "ridotte
alla metà" with a lodging; art. 91 (p. 123) is the same for the intermedi.
Art. 54 (pp. 97-98) does not name it: out of the TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.legno_cases import events_paid, month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")


@pytest.mark.parametrize(
    ("category", "level", "family", "lodging", "amount"),
    [
        pytest.param(
            WorkerCategory.OPERAIO, "AS1", 0, False, "1273.14", id="operaio-alone"
        ),
        pytest.param(
            WorkerCategory.OPERAIO, "AS1", 2, False, "2546.27", id="operaio-family"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, "AS2", 0, False, "1166.70", id="clerk-alone"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, "AS2", 2, False, "2333.39", id="clerk-family"
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, "AS2", 2, True, "1166.70", id="clerk-lodged"
        ),
    ],
)
def test_a_transfer(
    category: WorkerCategory, level: str, family: int, lodging: bool, amount: str
) -> None:
    """September 2026, no steps.

    AS1 1,728.95 + 517.76 = 2,246.71: x 17/30 = 1,273.14, x 34/30 = 2,546.27.
    AS2 1,804.61 + 518.45 + 10.33 = 2,333.39: whole, half, and half of the
    whole with a lodging.
    """
    event = TravelAllowanceEvent(
        date(2026, 9, 9),
        days=1,
        outside_municipality=True,
        meals_lodging="both" if lodging else "none",
        relocation=True,
        dependants=family,
    )

    assert events_paid(month(level, (2026, 9), event, category=category)) == [
        Decimal(amount)
    ]
