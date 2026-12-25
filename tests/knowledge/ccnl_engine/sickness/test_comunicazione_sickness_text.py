"""Area comunicazione art. 62: the sickness of the operai.

Signed text of 2018, PDF p. 52: "una integrazione [...] fino al raggiungimento
della paga globale di fatto. Questo dal 4º al 180º giorno. Se la malattia [...]
hanno una durata certificata superiore ai 6 giorni, il trattamento economico di
cui al 1° comma decorre dal 1º giorno".  Art. 59, same page: on a holiday "fino a
raggiungere la retribuzione che per detta festività l'operaio avrebbe percepito".

Level 4, March 2026: a day is 1,808.56 / 26 = 69.56; INPS pays half of it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import InpsSicknessBase
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.integration.ccnl_engine.sickness.builders import sickness_episode
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_SINCE_2025 = EmploymentPeriod(date(2025, 1, 1), None)
_BASE = InpsSicknessBase(Decimal("1808.56"), Decimal(0))


@pytest.mark.parametrize(
    ("first", "last", "paid"),
    [
        (date(2026, 3, 9), date(2026, 3, 11), {"abs": "208.68"}),
        (
            date(2026, 3, 9),
            date(2026, 3, 14),
            {"abs": "417.36", "inps": "104.34", "intg": "104.34"},
        ),
        (
            date(2026, 3, 9),
            date(2026, 3, 15),
            {"abs": "417.36", "crnz": "208.68", "inps": "104.34", "intg": "104.34"},
        ),
        (
            date(2026, 3, 9),
            date(2026, 3, 20),
            {"abs": "765.16", "crnz": "208.68", "inps": "278.24", "intg": "278.24"},
        ),
        (date(2026, 4, 23), date(2026, 4, 25), {"abs": "208.68", "crnz": "69.56"}),
    ],
    ids=["three-days", "six-days", "seven-days", "twelve-days", "25-april"],
)
def test_the_sickness_of_an_operaio(
    first: date, last: date, paid: dict[str, str]
) -> None:
    """The first three days are paid from a sickness of seven; a holiday always."""
    result = commercio_run(
        sickness_episode("s", first, last, None, _BASE),
        month=first.month,
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=_SINCE_2025,
    )

    found = {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert found == {k: Decimal(v) for k, v in paid.items()}


def test_nothing_past_the_180th_day() -> None:
    """From 1 August 2025 all of March 2026 is past it: INPS alone pays."""
    result = commercio_run(
        sickness_episode("s", date(2025, 8, 1), date(2026, 3, 31), None, _BASE),
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=_SINCE_2025,
    )

    names = {i.item_id.rsplit("_", 1)[-1] for i in result.pay_items}
    assert "inps" in names
    assert not names & {"intg", "crnz"}
