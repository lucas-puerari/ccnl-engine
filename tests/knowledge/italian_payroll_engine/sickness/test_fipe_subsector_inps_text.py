"""FIPE arts. 1, 190, 250 and 266, 2018 scan pp. 18-19, 134, 167-168, 175-176.

Beach establishments and day hotels (c. 1 a): "una indennità pari al 50 per
cento della retribuzione per i giorni di malattia dal quarto al ventesimo e pari
a due terzi [...] dal ventunesimo in poi, posta a carico dell'INPS".  The 80% and
the additional contribution of 0.77% (art. 190 c. 3) belong to the businesses the
CCNL classes as pubblici esercizi (INPS circ. 71/1985); art. 1 c. 1 lists the two
apart, and among the pubblici esercizi the bars "annessi a stabilimenti balneari".

Level 4 in November 2026: a day is 1,692.69 / 26 = 65.1035.  Sick from Monday 9
to Thursday 12 November, the fourth day after the waiting period: the base of
INPS is 65.1035 + 1,692.69 x 2 / 300 = 76.388.

- The two sections: 76.388 x 0.5 = 38.19, and 65.1035 x 0.28 = 18.23 from the
  employer, 56.42.  Before, 61.11 and 18.23, 79.34.
- The general rule: 76.388 x 0.8 = 61.11 and no more.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.sick_pay_supplement.services import (
    EMPLOYER_COMPONENT,
)
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.fipe_cases import run

_SECTIONS = pytest.mark.parametrize(
    "subsector", ["stabilimenti_balneari", "alberghi_diurni"]
)


def _fourth_day(subsector: str | None) -> dict[str, Decimal]:
    episode = SicknessEpisode(
        "s",
        date(2026, 11, 9),
        date(2026, 11, 12),
        inps_recognized=True,
        inps_base=InpsSicknessBase(
            theoretical_pay=Decimal("1692.69"),
            recurring_annual=Decimal(0),
            paid_days=26,
        ),
    )
    result = run(
        11,
        events=(episode,),
        employment={"category": WorkerCategory.OPERAIO},
        employer={"subsector": subsector},
    )
    return {
        i.item_id.rsplit("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def _employer_components(subsector: str | None) -> set[str]:
    result = run(11, employer={"subsector": subsector})
    return {c.name for c in result.contribution_breakdown.components}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@_SECTIONS
def test_a_sick_day_is_half_from_inps_and_the_share(subsector: str) -> None:
    """50% of the INPS base and 28% of the pay on the fourth day."""
    paid = _fourth_day(subsector)
    assert (paid["inps"], paid["intg"]) == (Decimal("38.19"), Decimal("18.23"))


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@_SECTIONS
def test_the_employer_pays_no_additional_contribution(subsector: str) -> None:
    """The 0.77% goes with the 80%."""
    assert EMPLOYER_COMPONENT not in _employer_components(subsector)


def test_an_attached_bar_keeps_the_general_rule() -> None:
    """With no sub-sector: 80% from INPS, and the 0.77% of the employer."""
    assert _fourth_day(None)["inps"] == Decimal("61.11")
    assert EMPLOYER_COMPONENT in _employer_components(None)
