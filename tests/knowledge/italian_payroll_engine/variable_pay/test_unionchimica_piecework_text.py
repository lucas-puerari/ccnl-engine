"""Chimica affini PMI art. 28 (CCNL 17 December 2009, PDF pp. 169-171), piecework.

"Un utile di cottimo non inferiore al 5% dei minimi di paga base, detratta la
contingenza di cui all'art. 19 del CCNL 14.5.1994".  That table (CNEL deposit 4513), in
lire: A 986.647, B 992.067, C 998.896, D 1.006.276; over 1,936.27, in euro, 509.56,
512.36, 515.89, 519.70.  Minimi of September 2026: 1,690.69, 1,830.43, 2,033.35,
2,267.00.  A month of 175 hours:

- A (1,690.69 - 509.56) x 5% = 59.06; B (1,830.43 - 512.36) x 5% = 65.90;
- C (2,033.35 - 515.89) x 5% = 75.87; D (2,267.00 - 519.70) x 5% = 87.37 (87.365).

40 hours at D are 87.365 / 175 x 40 = 19.97.  An average of 1.00 an hour: 80% while
the tariff settles, 32.00, 85% past two months, 34.00, whole for who goes to work by the
hour, 40.00; at 0.50, 16.00 is under the minimum, 19.97.

The TFR list of art. 63 (p. 266) names no piecework: 2,267.00 / 13.5 = 167.93, less the
worker's 0.5% on 2,267.00 + 100.00 + 12.92 (perequativo), 11.90, 156.03.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import PieceworkEvent
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, 9, ccnl="chimica-affini-pmi-unionchimica", hired=date(2026, 1, 1), level="D"
)
_DAY = date(2026, 9, 30)
_MONTH = PieceworkEvent(_DAY, Decimal(175), Decimal(0))


@pytest.mark.parametrize("subsector", ["chimica", "concia"])
@pytest.mark.parametrize(
    ("level", "least"),
    [("A", "59.06"), ("B", "65.90"), ("C", "75.87"), ("D", "87.37")],
)
def test_the_least_profit_of_a_month(level: str, least: str, subsector: str) -> None:
    """One table for the Chimica and the Concia."""
    month = run(_MONTH, level=level, subsector=subsector)

    assert paid(month, "_piecework_minimum") == Decimal(least)


def test_a_level_of_no_operai_has_none() -> None:
    """Group 4 of art. 11 ends at D."""
    month = run(_MONTH, level="E", category=WorkerCategory.IMPIEGATO)

    assert paid(month, "_piecework_minimum") == Decimal(0)


def test_a_part_timer_has_the_same_hour() -> None:
    """Half the month, half the profit of a month: 43.68."""
    half = PieceworkEvent(_DAY, Decimal("87.5"), Decimal(0))
    month = run(half, week=(20, 40))

    assert paid(month, "_piecework_minimum") == Decimal("43.68")


@pytest.mark.parametrize(
    ("kind", "average", "suffix", "amount"),
    [
        pytest.param("settling", "1", "minimum", "32.00", id="settling"),
        pytest.param("settling", "0.50", "minimum", "19.97", id="settling-low"),
        pytest.param("long_settling", "1", "minimum", "34.00", id="past-two-months"),
        pytest.param("average", "1", "average", "40.00", id="moved-to-time-work"),
    ],
)
def test_the_average_of_the_quarter_before(
    kind: str, average: str, suffix: str, amount: str
) -> None:
    """Points 11, 16 and 19, forty hours."""
    event = PieceworkEvent(
        _DAY,
        Decimal(40),
        Decimal(0),
        kind,  # type: ignore[arg-type]
        average_profit=Decimal(average),
    )

    assert paid(run(event), f"_piecework_{suffix}") == Decimal(amount)


def test_the_profit_is_out_of_the_tfr() -> None:
    """A profit of 100.00, over the minimum, is paid and not counted."""
    month = run(PieceworkEvent(_DAY, Decimal(175), Decimal(100)))

    assert paid(month, "_evt0_piecework") == Decimal(100)
    assert paid(month, "_piecework_minimum") == Decimal(0)
    assert paid(month, "tfr_2026-09-regular") == Decimal("156.03")


def test_an_apprentice_does_not_work_by_piecework() -> None:
    """Renewal of 26 July 2016, p. 3: "l'apprendista non può lavorare a cottimo"."""
    apprentice = Apprentice(months_elapsed=8)

    with pytest.raises(InvalidInputError, match="apprentice"):
        run(_MONTH, apprentice=apprentice)
