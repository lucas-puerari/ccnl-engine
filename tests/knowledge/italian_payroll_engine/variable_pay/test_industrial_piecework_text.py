"""Signed piecework floors and guarantees on declared eligible hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import PieceworkEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CONFIMI = "metalmeccanico-confimi-pmi"
_CERAMICA = "ceramica-industria-confindustria"
_SANITARIA = "ceramica-sanitaria-stoviglieria-confindustria"
_MINIERE = "attivita-minerarie-assorisorse"
_LAVANDERIE = "lavanderie-industriali-assosistema"
_LEGNO = "legno-arredamento-federlegno"
_CALZATURE = "calzaturiero-assocalzaturifici"
_LATERIZI = "laterizi-industria-f021"
_CONCIA = "concia-unic"
_MATERIALI = "materiali-costruzione-lapidei-confapi"
_DAY = date(2026, 9, 27)
_HIRED = date(2026, 1, 1)


def _regular(agreement: str, level: str, event: PieceworkEvent) -> PeriodResult:
    return run(
        9, event, ccnl=agreement, level=level, hired=_HIRED, company_premium=True
    )


@pytest.mark.parametrize(
    ("agreement", "level", "amount"),
    [
        pytest.param(
            _CONFIMI, "4", "1.07", marks=pytest.mark.census(_CONFIMI), id="confimi"
        ),
        pytest.param(
            _CERAMICA, "D2", "3.67", marks=pytest.mark.census(_CERAMICA), id="ceramica"
        ),
        pytest.param(
            _SANITARIA,
            "D2",
            "3.53",
            marks=pytest.mark.census(_SANITARIA),
            id="sanitaria",
        ),
    ],
)
def test_tabular_floor(agreement: str, level: str, amount: str) -> None:
    """Use 8/173 times the monthly floor.

    Confimi: 1.1% of 2101.93. Ceramica: 4% of 1919.29 + 62.86 or
    1732.44 + 173.58, respectively.
    """
    result = _regular(agreement, level, PieceworkEvent(_DAY, Decimal(8), Decimal(0)))
    assert paid(result, "_piecework_minimum") == Decimal(amount)


@pytest.mark.census(_CONFIMI)
def test_confimi_settling() -> None:
    """Art. 33(10): 8 hours at the prior quarter's EUR 2/hour, less EUR 3 paid."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(3), "settling", average_profit=Decimal(2)
    )
    assert paid(_regular(_CONFIMI, "4", event), "_piecework_minimum") == Decimal(13)


@pytest.mark.parametrize(
    ("agreement", "level"),
    [
        pytest.param(_CONFIMI, "4", marks=pytest.mark.census(_CONFIMI), id="confimi"),
        pytest.param(
            _LAVANDERIE, "A2", marks=pytest.mark.census(_LAVANDERIE), id="lavanderie"
        ),
        pytest.param(_LEGNO, "AE2", marks=pytest.mark.census(_LEGNO), id="legno"),
        pytest.param(
            _CALZATURE, "2", marks=pytest.mark.census(_CALZATURE), id="calzature"
        ),
        pytest.param(
            _LATERIZI, "C", marks=pytest.mark.census(_LATERIZI), id="laterizi"
        ),
        pytest.param(_MINIERE, "5", marks=pytest.mark.census(_MINIERE), id="miniere"),
    ],
)
def test_average_on_paid_hours(agreement: str, level: str) -> None:
    """Caller supplies the applicable historical profit: 8 hours x EUR 2 = EUR 16."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(0), "average", average_profit=Decimal(2)
    )
    assert paid(_regular(agreement, level, event), "_piecework_average") == Decimal(16)


@pytest.mark.parametrize(
    ("agreement", "level"),
    [
        pytest.param(_CONFIMI, "4", marks=pytest.mark.census(_CONFIMI), id="confimi"),
        pytest.param(
            _LAVANDERIE, "A2", marks=pytest.mark.census(_LAVANDERIE), id="lavanderie"
        ),
        pytest.param(_CONCIA, "D1", marks=pytest.mark.census(_CONCIA), id="concia"),
        pytest.param(
            _MATERIALI, "5", marks=pytest.mark.census(_MATERIALI), id="materiali"
        ),
    ],
)
def test_average_in_christmas_pay(agreement: str, level: str) -> None:
    """Full accrued month using 173 reference hours at EUR 2, or EUR 346."""
    event = PieceworkEvent(
        date(2026, 12, 27),
        Decimal(173),
        Decimal(0),
        "average",
        average_profit=Decimal(2),
    )
    result = run(
        12,
        event,
        thirteenth=True,
        ccnl=agreement,
        level=level,
        hired=_HIRED,
        company_premium=True,
    )
    assert paid(result, "_piecework_average") == Decimal(346)


@pytest.mark.census(_MINIERE)
def test_mining_settling() -> None:
    """Art. 8(12): EUR 2 per hour x 10 hours x 80% or 85%."""
    short = PieceworkEvent(
        _DAY, Decimal(10), Decimal(0), "settling", average_profit=Decimal(2)
    )
    long = PieceworkEvent(
        _DAY, Decimal(10), Decimal(0), "long_settling", average_profit=Decimal(2)
    )
    assert paid(_regular(_MINIERE, "5", short), "_piecework_minimum") == Decimal(16)
    assert paid(_regular(_MINIERE, "5", long), "_piecework_minimum") == Decimal(17)


@pytest.mark.census(_LAVANDERIE)
def test_shift_break() -> None:
    """Art. 69: half an hour at EUR 2/hour is EUR 1 of profit."""
    event = PieceworkEvent(
        _DAY, Decimal("0.5"), Decimal(0), "shift_break", average_profit=Decimal(2)
    )
    assert paid(_regular(_LAVANDERIE, "A2", event), "_piecework_minimum") == Decimal(1)


@pytest.mark.census(_CALZATURE)
def test_footwear_special_settling() -> None:
    """Art. 82(d): after month one, 8 hours x 80% x EUR 2 = EUR 12.80."""
    event = PieceworkEvent(
        _DAY, Decimal(8), Decimal(0), "long_settling", average_profit=Decimal(2)
    )
    result = _regular(_CALZATURE, "2", event)
    assert paid(result, "_piecework_minimum") == Decimal("12.80")
