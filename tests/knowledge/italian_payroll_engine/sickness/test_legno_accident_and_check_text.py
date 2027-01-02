"""Legno arredamento: work accidents, sick apprentices and missed checks.

CCNL of 2010, art. 75 B (PDF pp. 112-113), renewal of 2026 pp. 41-42, 45 and 48:
from the day after the accident up to twelve months "fino a raggiungere il 100%
della normale retribuzione", the INAIL indemnity advanced by the firm; the same
for the intermedi, the impiegati and the apprentices (art. 128, p. 145).

Art. 127 B and p. 149: a sick apprentice has the pay of the operai or impiegati.

Art. 48 (pp. 95-96): the worker a check does not find at home loses the pay "per
i primi 10 giorni e in misura pari alla metà per i giorni successivi".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.legno_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_FROM = date(2026, 9, 7)
_TO = date(2026, 9, 20)
_APPRENTICE = {
    "contract_type": Apprentice(months_elapsed=30, hired_on_unemployment_benefit=False)
}


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.parametrize(
    ("category", "level", "absence"),
    [
        pytest.param(_OPERAIO, "AS1", "954.90", id="operaio"),
        pytest.param(_IMPIEGATO, "AS2", "987.20", id="impiegato"),
    ],
)
def test_a_work_accident(category: WorkerCategory, level: str, absence: str) -> None:
    """Hurt on 7 September, back on the 21st: eleven weekdays after the day.

    11 x 2,257.04 / 26 = 954.90 and 11 x 2,333.39 / 26 = 987.20, given back whole
    by the three days of the firm, INAIL and the top-up (a cent of rounding).
    """
    paid = _items(
        month(level, (2026, 9), WorkInjuryEvent(_FROM, _TO), category=category)
    )

    assert paid["abs"] == Decimal(absence)
    assert paid["inail"] > 0
    given = paid["crnz"] + paid["inail"] + paid["intg"]
    assert abs(given - paid["abs"]) <= Decimal("0.01")


@pytest.mark.parametrize(
    "event",
    [
        pytest.param(WorkInjuryEvent(_FROM, _TO), id="accident"),
        pytest.param(SicknessEpisode("ill", _FROM, _TO), id="illness"),
    ],
)
def test_an_apprentice_is_paid_as_the_others(
    event: SicknessEpisode | WorkInjuryEvent,
) -> None:
    """An apprentice of AE4 keeps the whole pay, ill or hurt at work."""
    result = month(
        "AE4",
        (2026, 9),
        event,
        hired=date(2024, 3, 1),
        category=_IMPIEGATO,
        employment=_APPRENTICE,
    )
    paid = _items(result)
    given = sum((v for k, v in paid.items() if k != "abs"), Decimal(0))

    assert paid["abs"] > 0
    assert abs(given - paid["abs"]) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("missed", "paid"),
    [
        pytest.param(False, "1615.43", id="found"),
        pytest.param(True, "403.86", id="missed"),
    ],
)
def test_a_check_that_does_not_find_the_worker(missed: bool, paid: str) -> None:
    """AS2 impiegato ill from 7 to 26 September, 2,333.39 / 26 = 89.7458 a day.

    Eighteen weekdays, 1,615.43.  Not found on the 7th: nothing to the 16th,
    then nine weekdays at half pay, 9 x 89.7458 / 2 = 403.86.
    """
    episode = SicknessEpisode(
        "ill", _FROM, date(2026, 9, 26), missed_check_on=_FROM if missed else None
    )
    found = _items(month("AS2", (2026, 9), episode, category=_IMPIEGATO))

    assert sum((v for k, v in found.items() if k != "abs"), Decimal(0)) == Decimal(paid)
