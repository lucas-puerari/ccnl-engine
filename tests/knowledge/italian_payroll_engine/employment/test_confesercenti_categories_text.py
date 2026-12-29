"""Confesercenti terziario: the category each level admits (2026 text).

Signed text of 27 February 2026, art. 113 (p. 73): "la distinzione tra quadri,
personale con mansioni impiegatizie e personale con mansioni non impiegatizie,
viene mantenuta".  Art. 115 (pp. 74-82) has heads and "lavoratori di concetto"
at levels I and II, and names the operaio at levels III to VI; level VII is
the cleaning staff.  From level III down the caller states the category.

An illness from 9 to 20 March 2026 at level IV: February paid 1,257.46 +
524.22 + 2 scatti x 20.66 = 1,823.00 for 24 days.  INPS pays 50% from the
fourth day, 12 March, on a day of 1,823 / 24 and, for the 13th and 14th,
1,823 x 2 / 12 / 25 for an operaio: 88.11, for the eight weekdays 352.45.  An
impiegato has (1,823 + 303.83) / 30 = 70.89, for the nine days 319.03.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "terziario-confesercenti"
_UNKNOWN = "sickness_inps_cover_unknown"


def _ill(category: WorkerCategory | None, days: int | None) -> PeriodResult:
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1823.00"), recurring_annual=Decimal(0), paid_days=days
    )
    episode = SicknessEpisode(
        "illness", date(2026, 3, 9), date(2026, 3, 20), inps_base=base
    )
    return commercio_run(episode, ccnl_id=_CCNL, level_code="IV", category=category)


def test_the_category_of_each_level() -> None:
    """Fixed at Q, I, II and for the operatori di vendita, stated elsewhere."""
    fixed = {lv.code: lv.category for lv in load_ccnl(_CCNL).levels}

    assert fixed == {
        "Q": WorkerCategory.QUADRO,
        **dict.fromkeys(("I", "II", "OV1", "OV2"), WorkerCategory.IMPIEGATO),
        **dict.fromkeys(("III", "IV", "V", "VI", "VII")),
    }


@pytest.mark.parametrize(
    ("category", "days", "inps"),
    [
        (WorkerCategory.OPERAIO, 24, "352.45"),
        (WorkerCategory.IMPIEGATO, None, "319.03"),
    ],
    ids=["operaio", "impiegato"],
)
def test_the_inps_share_of_an_illness(
    category: WorkerCategory, days: int | None, inps: str
) -> None:
    """The base of the category of the worker, and its days."""
    result = _ill(category, days)

    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal(inps)]


def test_a_category_not_stated_stops_the_payslip() -> None:
    """No category is guessed: the run says which fact is missing."""
    assert _UNKNOWN in {i.code for i in _ill(None, 24).issues if i.blocks}
