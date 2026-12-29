"""Agenzie di viaggio FIAVET arts. 54 and 55: the category each level admits.

Art. 55 c. 3 of the CCNL of 24 July 2019 (PDF p. 30) keeps the "differenziazioni
tra mansioni impiegatizie e mansioni non impiegatizie".  Art. 54 as rewritten in
2024 (signed copy, pp. 18-23) gives management and coordination to levels 1 and
2, has the "lavoratori specializzati provetti" at 3, work "tecnico-pratica" at
4, the "autista" beside the "fatturista" at 5, the carrying of files at 6S, the
"custode" at 6 and the cleaning staff at 7.

A driver of level 5 ill from 9 to 20 March 2026, on a February of 1,800.00 paid
for 24 days: a day is 1,800 / 24 and, for the 13th and 14th, 1,800 x 2 / 12 / 25,
87.00; INPS pays 50% from 12 March on the eight weekdays, 348.00.  An impiegato
has (1,800 + 300) / 30 = 70.00, for the nine days 315.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")

_CCNL = "agenzie-viaggio-fiavet"


def test_the_category_of_each_level() -> None:
    """Fixed where the article has one kind of work, stated elsewhere."""
    fixed = {lv.code: lv.category for lv in load_ccnl(_CCNL).levels}

    assert fixed == {
        **dict.fromkeys(("QA", "QB"), WorkerCategory.QUADRO),
        **dict.fromkeys(("1", "2"), WorkerCategory.IMPIEGATO),
        **dict.fromkeys(("3", "4", "5", "6S", "6")),
        "7": WorkerCategory.OPERAIO,
    }


@pytest.mark.parametrize(
    ("category", "days", "inps", "stopped"),
    [
        (WorkerCategory.OPERAIO, 24, ["348.00"], False),
        (WorkerCategory.IMPIEGATO, None, ["315.00"], False),
        (None, 24, [], True),
    ],
    ids=["operaio", "impiegato", "not-stated"],
)
def test_the_illness_of_a_level_five(
    category: WorkerCategory | None,
    days: int | None,
    inps: list[str],
    *,
    stopped: bool,
) -> None:
    """The INPS base of the category, or the fact that is missing."""
    base = InpsSicknessBase(
        theoretical_pay=Decimal("1800.00"), recurring_annual=Decimal(0), paid_days=days
    )
    result = commercio_run(
        SicknessEpisode("illness", date(2026, 3, 9), date(2026, 3, 20), inps_base=base),
        ccnl_id=_CCNL,
        level_code="5",
        category=category,
    )
    blockers = {i.code for i in result.issues if i.blocks}

    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal(a) for a in inps]
    assert ("sickness_inps_cover_unknown" in blockers) is stopped
