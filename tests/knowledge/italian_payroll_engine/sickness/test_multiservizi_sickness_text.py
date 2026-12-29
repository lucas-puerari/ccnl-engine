"""Multiservizi art. 51: the sick pay of the operai, impiegati and quadri.

CCNL of 8 June 2021, PDF pp. 63-66, and art. 10, Quadri, point 7 (p. 23).
Ill from 1 January 2026; a working day is a 22nd of the globale.

- Operai: the net pay whole to the 180th day, then half of the gross one to
  the 270th, with no INPS indemnity.  Day 270 is 27 September: 19 working
  days of level 4, 1,442.86 / 22 x 19 / 2 = 623.05.
- Impiegati: whole for five months, half for the seven after them; the quadri
  have the rules of the impiegati.
- Apprentices: "lo stesso trattamento normativo" of the qualified workers
  (Allegato 8, p. 122), so the same top-up, on the pay of an apprentice.
- The job is kept twelve months in thirty-six: 365 days, to 31 December.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    IMPIEGATO,
    OPERAIO,
    QUADRO,
    month,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]


def _paid(
    ccnl: str, number: int, level: str, category: WorkerCategory
) -> dict[str, Decimal]:
    """Return the items of the illness: deduction, INPS, employer's share.

    Returns:
        The amounts by the last part of the item id.
    """
    ill = SicknessEpisode("ill", date(2026, 1, 1), date(2026, 12, 31))
    result = month(ccnl, number, level, category, ill)
    return {
        i.item_id.rpartition("_evt0_")[2]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


@pytest.mark.parametrize(
    ("level", "category", "anip", "cooperative"),
    [
        ("4", OPERAIO, "623.05", "661.08"),
        ("4", IMPIEGATO, "721.43", "765.47"),
        ("Q", QUADRO, "1070.46", "1146.15"),
    ],
    ids=["operaio", "impiegato", "quadro"],
)
def test_half_the_pay_in_september(
    level: str, category: WorkerCategory, anip: str, cooperative: str
) -> None:
    """The operaio to the 27th, the others the whole month; no INPS."""
    for ccnl, amount in ((ANIP, anip), (COOP, cooperative)):
        paid = _paid(ccnl, 9, level, category)

        assert paid["intg"] == Decimal(amount)
        assert "inps" not in paid


@pytest.mark.parametrize("level", ["4", "Q"], ids=["impiegato", "quadro"])
def test_the_whole_gross_pay_in_the_first_five_months(level: str) -> None:
    """March: what INPS leaves of the gross pay is of the employer."""
    category = QUADRO if level == "Q" else IMPIEGATO
    for ccnl in (ANIP, COOP):
        paid = _paid(ccnl, 3, level, category)

        assert paid["inps"] + paid["intg"] == paid["abs"]


@pytest.mark.parametrize(
    ("ccnl", "amount"), [(ANIP, "48.66"), (COOP, "52.10")], ids=["anip", "cooperative"]
)
def test_the_quadro_in_june(ccnl: str, amount: str) -> None:
    """Until the 29th INPS pays more than the half; half a day on the 30th."""
    assert _paid(ccnl, 6, "Q", QUADRO)["intg"] == Decimal(amount)


def test_the_operaio_after_the_270th_day() -> None:
    """October: the job is kept, nothing is paid."""
    for ccnl in (ANIP, COOP):
        paid = _paid(ccnl, 10, "2", OPERAIO)

        assert "abs" in paid
        assert not paid.get("intg")


def test_an_apprentice_has_the_sick_pay_of_the_operai() -> None:
    """Ill from 2 to 31 March 2026 at level 1: 1,274.61, a day 57.94.

    INPS 12 days at a half and 7 at 66.66%, 617.97.  The 19 days, 1,100.80, less
    617.97 / 0.9359, the net share of an apprentice, leave 440.51 to the firm.
    """
    apprentice = Apprentice(months_elapsed=6, hired_on_unemployment_benefit=False)
    ill = SicknessEpisode("ill", date(2026, 3, 2), date(2026, 3, 31))
    result = month(COOP, 3, "2", OPERAIO, ill, contract_type=apprentice)
    found = {i.item_id.rpartition("_evt0_")[2]: i.amount for i in result.pay_items}

    assert found["intg"] == Decimal("440.51")
