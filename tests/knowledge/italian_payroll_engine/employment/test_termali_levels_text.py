"""Aziende termali (CCNL of 8 October 2024): the qualifiche of each level.

Art. 15, nota a verbale (PDF pp. 31-32): "b) qualifica impiegatizia: [...]
declaratoria dei livelli 2, 3, 4 e 5, primo alinea; c) qualifica categoria
intermedia: declaratoria dei livelli 2 e 3, secondo alinea; d) qualifica
operaia: declaratoria del livello 3, terzo alinea; declaratoria dei livelli 4
e 5, secondo alinea [...]".  Art. 24 (p. 40) prints the premiums of "Operai e
Int." and of "Impiegati": lavoro festivo 50% and 65%, notturno 45% and 50%.

Hired in January 2018, paid in March 2026; the hour is the monthly pay over
173.33: level 2 1,964.49 / 173.33 = 11.3338, level 3 1,730.46 / 173.33 =
9.9836, level 4 1,627.86 / 173.33 = 9.3917.  The percentages are on the same
without the EDR of 10.32, which c. XII does not list: 11.2743, 9.9241 and
9.3321.  Two hours of overtime on Sunday 15 March,
the day of the weekly rest:

- level 4: operaio 18.783 + 9.3321 x 2 x 0.50 = 28.12, impiegato x 0.65 = 30.92;
- level 3: 29.89 and 32.87; level 2: intermedio 33.94, impiegato 37.32.

Four hours of ordinary night: 9.3321 x 4 x 0.45 = 16.80 and x 0.50 = 18.66,
intermedio of level 2 11.2743 x 4 x 0.45 = 20.29.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeKind
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("aziende-termali-federterme")

_CCNL = "aziende-termali-federterme"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_NONE, _INT = frozenset[str](), frozenset({"intermedio"})
_SUNDAY = OvertimeEvent(date(2026, 3, 15), Decimal(2), kind=OvertimeKind.REST_DAY)
_NIGHT = NightShiftEvent(date(2026, 3, 10), hours=Decimal(4))


def _paid(
    level: str,
    category: WorkerCategory | None,
    roles: frozenset[str] | None,
    event: OvertimeEvent | NightShiftEvent,
) -> list[Decimal]:
    result = march_run(_CCNL, level, category, event, roles=roles)
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


@pytest.mark.parametrize(
    ("level", "category", "roles", "amount"),
    [
        pytest.param("4", _O, _NONE, "28.12", id="operaio-of-4"),
        pytest.param("4", _I, _NONE, "30.92", id="impiegato-of-4"),
        pytest.param("2", _I, _NONE, "37.32", id="impiegato-of-2"),
        pytest.param("2", _I, _INT, "33.94", id="intermedio-of-2"),
        pytest.param("3", _I, _NONE, "32.87", id="impiegato-of-3"),
        pytest.param("3", _I, _INT, "29.89", id="intermedio-of-3"),
        pytest.param("3", _O, _NONE, "29.89", id="operaio-of-3"),
        pytest.param("3", _O, _INT, "29.89", id="both-of-3"),
        pytest.param("3", None, _INT, "29.89", id="intermedio-of-3-no-category"),
    ],
)
def test_the_sunday_premium_of_each_qualifica(
    level: str, category: WorkerCategory | None, roles: frozenset[str], amount: str
) -> None:
    """An intermedio has the operai's, once, however he is stated."""
    assert _paid(level, category, roles, _SUNDAY) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("level", "category", "roles", "amount"),
    [
        pytest.param("4", _O, _NONE, "16.80", id="operaio-of-4"),
        pytest.param("4", _I, _NONE, "18.66", id="impiegato-of-4"),
        pytest.param("2", _I, _INT, "20.29", id="intermedio-of-2"),
    ],
)
def test_the_ordinary_night_of_each_qualifica(
    level: str, category: WorkerCategory, roles: frozenset[str], amount: str
) -> None:
    """Row 5, "Lavoro notturno non compreso in turno": 45% and 50%."""
    assert _paid(level, category, roles, _NIGHT) == [Decimal(amount)]


@pytest.mark.parametrize("level", ["3", "4", "5"])
def test_a_category_not_stated_is_asked_for(level: str) -> None:
    """The two hours without a premium, and a blocker that names the fact."""
    result = march_run(_CCNL, level, None, _SUNDAY)

    assert "premium_category_unknown" in {i.code for i in result.issues}
    assert "category" in {b.detail for b in result.blockers}


@pytest.mark.parametrize("level", ["3", "4", "5"])
def test_an_ordinary_month_asks_nothing(level: str) -> None:
    """The pay of the month is that of the level for every qualifica."""
    result = march_run(_CCNL, level, None)

    assert result.period_gross == march_run(_CCNL, level, _O).period_gross
    assert "premium_category_unknown" not in {i.code for i in result.issues}


@pytest.mark.parametrize("level", ["2", "3"])
def test_the_roles_are_asked_where_the_intermedi_are(level: str) -> None:
    """Without Employment.roles the run is refused, naming it."""
    with pytest.raises(MissingRequiredFactError, match=r"Employment\.roles"):
        _paid(level, None, None, _SUNDAY)
    with pytest.raises(InvalidInputError, match=r"Employment\.roles"):
        _paid(level, None, None, _NIGHT)
