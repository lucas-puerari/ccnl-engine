"""Legno arredamento: transfers with a change of home, and trasferte.

CCNL of 2010.  Art. 71 (PDF pp. 109-110), operai: "17/30 di retribuzione base
(minimo tabellare e contingenza) se celibe e 34/30 di retribuzione base se con
familiari viventi a carico".  Art. 106 (p. 133), impiegati: "una mensilità di
normale retribuzione" with a family, "mezza mensilità" without, and "ridotte
alla metà" with a lodging; art. 91 (p. 123) is the same for the intermedi.
Art. 54 (pp. 97-98) does not name it: out of the TFR.

Renewal of 2026 (p. 51), for every category: "30% della normale retribuzione
giornaliera" for a mission over 24 hours, "20%" after the first month.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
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


@pytest.mark.parametrize(
    ("category", "level", "over", "amount"),
    [
        pytest.param(WorkerCategory.OPERAIO, "AS1", False, "78.12", id="operaio"),
        pytest.param(
            WorkerCategory.OPERAIO, "AS1", True, "52.08", id="operaio-second-month"
        ),
        pytest.param(WorkerCategory.IMPIEGATO, "AS2", False, "80.76", id="clerk"),
        pytest.param(
            WorkerCategory.IMPIEGATO, "AS2", True, "53.85", id="clerk-second-month"
        ),
    ],
)
def test_three_days_of_trasferta(
    category: WorkerCategory, level: str, over: bool, amount: str
) -> None:
    """2,257.04 / 26 x 30% = 26.04 a day, 78.12; AS2 26.92, 80.76.

    Past the first month 20%: 17.36 and 52.08, 17.95 and 53.85.
    """
    event = TravelAllowanceEvent(
        date(2026, 9, 9),
        days=3,
        outside_municipality=True,
        meals_lodging="none",
        mission_hours=Decimal(72),
        mission_over_month=over,
    )

    assert events_paid(month(level, (2026, 9), event, category=category)) == [
        Decimal(amount)
    ]


def test_no_trasferta_up_to_24_hours() -> None:
    """Nothing when the absence does not last more than 24 hours."""
    event = TravelAllowanceEvent(
        date(2026, 9, 9),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        mission_hours=Decimal(24),
    )

    assert sum(events_paid(month("AS1", (2026, 9), event))) == 0


@pytest.mark.parametrize(
    ("relocation", "amount"),
    [
        pytest.param(False, "80.76", id="trasferta"),
        pytest.param(True, "2333.39", id="transfer"),
    ],
)
def test_the_guarantee_element_stays_out(relocation: bool, amount: str) -> None:
    """Text of 2020, art. 39.2 (p. 45): "omnicomprensivi di tutti gli istituti".

    The firm without a second-level agreement pays 25.00 a month and the same
    amounts of the two tests above.
    """
    event = TravelAllowanceEvent(
        date(2026, 9, 9),
        days=1 if relocation else 3,
        outside_municipality=True,
        meals_lodging="none",
        mission_hours=None if relocation else Decimal(72),
        relocation=relocation,
        dependants=2 if relocation else 0,
    )
    clerk = WorkerCategory.IMPIEGATO
    result = month("AS2", (2026, 9), event, category=clerk, second_level=False)

    assert events_paid(result) == [Decimal(amount)]


def test_a_trasferta_needs_no_category_and_a_transfer_does() -> None:
    """AS2 holds operai and impiegati: 80.76 for both, as worked out above.

    The transfer is 17/30 of the base pay for the one and half a month for the
    other: without the category the run asks for it.
    """
    days = TravelAllowanceEvent(
        date(2026, 9, 9),
        days=3,
        outside_municipality=True,
        meals_lodging="none",
        mission_hours=Decimal(72),
    )
    transfer = replace(days, days=1, mission_hours=None, relocation=True)

    assert events_paid(month("AS2", (2026, 9), days, category=None)) == [
        Decimal("80.76")
    ]
    with pytest.raises(MissingRuleError, match="state the category"):
        month("AS2", (2026, 9), transfer, category=None)
