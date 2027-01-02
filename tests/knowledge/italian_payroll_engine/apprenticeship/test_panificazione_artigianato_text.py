"""Artisan bakeries, art. 58 (PDF pp. 112-113 of the FLAI print): apprentice pay.

Settore Panificazione, share of the retribuzione tabellare by semester:

- Gruppo A: 1° 70 70 75 75 84 84 90 90 100 100; 2° 70 70 75 75 88 88 93 100 100;
  3° 70 70 75 95 95 95 100 100.
- Gruppo B: 1° 70 70 75 75 84 84; 2° 70 70 75 75 88 88;
  3° 70 70 75 75 88 88 93 95 100; 4° 70 70 75 95 95 100.

P. 112: "La retribuzione dell'apprendista non potrà superare [...] la
retribuzione netta del lavoratore non apprendista di analogo livello".  The
worker pays INPS 9.19% and the apprentice 5.84%: the cap is the pay of the level
times 0.9081 / 0.9416.

Pay of May 2026 (arts. 32 and 33): A1S 2,212.14; A1 2,056.49; A2 1,926.17;
A3 1,764.01; B1 2,165.23; B2 1,779.52; B3S 1,732.35; B3 1,675.99.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "panificazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_PROGRAMME = {
    "A1S": 60,
    "A1": 60,
    "A2": 54,
    "A3": 48,
    "B1": 36,
    "B2": 36,
    "B3S": 54,
    "B3": 36,
}


def _pay(
    level: str,
    elapsed: int,
    track: str | None = None,
    hired: date = date(2026, 5, 1),
) -> Decimal:
    return run(
        "regular",
        5,
        ccnl=_AGREEMENT,
        hired=hired,
        employment={
            "level_code": level,
            "category": WorkerCategory.QUADRO
            if level == "A1S"
            else WorkerCategory.OPERAIO,
            "contract_type": Apprentice(
                elapsed, track, programme_months=_PROGRAMME[level]
            ),
        },
    ).period_gross


@pytest.mark.parametrize(
    ("level", "elapsed", "pay"),
    [
        # 70%, 75% and 84% of 2,212.14: the track printed for A1S and A1.
        pytest.param("A1S", 2, "1548.50", id="a1s-first-semester-70"),
        pytest.param("A1S", 14, "1659.11", id="a1s-third-semester-75"),
        pytest.param("A1S", 26, "1858.20", id="a1s-fifth-semester-84"),
        pytest.param("A1", 26, "1727.45", id="a1-fifth-semester-84"),
        pytest.param("A1", 38, "1850.84", id="a1-seventh-semester-90"),
        # 88% and 93% of 1,926.17, then the cap 1,857.64.
        pytest.param("A2", 20, "1444.63", id="a2-fourth-semester-75"),
        pytest.param("A2", 26, "1695.03", id="a2-fifth-semester-88"),
        pytest.param("A2", 38, "1791.34", id="a2-seventh-semester-93"),
        pytest.param("A2", 44, "1857.64", id="a2-eighth-semester-capped"),
        # 75% and 95% of 1,764.01, then the cap 1,701.25.
        pytest.param("A3", 14, "1323.01", id="a3-third-semester-75"),
        pytest.param("A3", 20, "1675.81", id="a3-fourth-semester-95"),
        pytest.param("A3", 32, "1675.81", id="a3-sixth-semester-95"),
        pytest.param("A3", 38, "1701.25", id="a3-seventh-semester-capped"),
        pytest.param("B1", 26, "1818.79", id="b1-fifth-semester-84"),
        pytest.param("B2", 26, "1565.98", id="b2-fifth-semester-88"),
        # 93% and 95% of 1,732.35, then the cap 1,670.72.
        pytest.param("B3S", 38, "1611.09", id="b3s-seventh-semester-93"),
        pytest.param("B3S", 44, "1645.73", id="b3s-eighth-semester-95"),
        pytest.param("B3S", 50, "1670.72", id="b3s-ninth-semester-capped"),
        # 95% of 1,675.99, then the cap 1,616.36.
        pytest.param("B3", 20, "1592.19", id="b3-fourth-semester-95"),
        pytest.param("B3", 32, "1616.36", id="b3-sixth-semester-capped"),
    ],
)
def test_the_share_of_the_semester(level: str, elapsed: int, pay: str) -> None:
    """The month after ``elapsed`` months: table of p. 113, cap of p. 112.

    Hired this month, the earlier months of training done elsewhere: no scatto.
    """
    assert _pay(level, elapsed) == Decimal(pay)


def test_the_track_is_named_after_the_level_it_ends_in() -> None:
    """P. 113, Gruppo B, 4°: 75% of 1,675.99 in the third semester, 1,256.99."""
    assert _pay("B3", 14, track="gruppo_b3_addetti") == Decimal("1256.99")


def test_the_scatto_of_an_apprentice_is_added_to_the_share() -> None:
    """P. 120: "L'importo dello scatto di anzianità [...] è di 10 euro".

    Hired on 1 September 2023, 32 months: 95% of 1,764.01, 1,675.81, and the
    scatto of the first two years; the cap, 1,780.02 x 0.9081 / 0.9416, is 1,716.69.
    """
    assert _pay("A3", 32, hired=date(2023, 9, 1)) == Decimal("1685.81")
