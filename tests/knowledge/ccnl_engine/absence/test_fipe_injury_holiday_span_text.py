"""FIPE: a holiday near a Sunday in a work injury is a whole day.

Art. 131 c. 4, PDF pp. 102-104: "A tutto il personale assente nelle giornate di
festività, per riposo settimanale, per malattia, infortunio, dovrà essere
corrisposta una giornata di retribuzione".

Level 4, 1,692.69 a month, hurt on Wednesday 2 December 2026 and away to the
8th.  INAIL pays 1,692.69 / 172 x 40 / 6 x 60% = 39.3649 on Sunday 6, Monday 7
and Tuesday 8.  The 7th is 65.1035 against the 78.73 of the first two days:
nothing.  The 8th is 65.1035 - 39.3649 = 25.74.  Compared all together the
three days gave 130.21 - 118.09 = 12.12.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.events import WorkInjuryEvent
from tests.knowledge.ccnl_engine.turismo_cases import run


@pytest.mark.parametrize(
    "ccnl",
    [
        pytest.param(
            "pubblici-esercizi-fipe-angem",
            marks=pytest.mark.census("pubblici-esercizi-fipe-angem"),
        ),
        pytest.param(
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
            marks=pytest.mark.census(
                "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
            ),
        ),
    ],
)
def test_a_holiday_after_a_sunday_is_a_whole_day(ccnl: str) -> None:
    """The employer's part of 8 December."""
    result = run(
        "regular",
        12,
        ccnl=ccnl,
        events=(WorkInjuryEvent(date(2026, 12, 2), date(2026, 12, 8)),),
    )
    paid = {i.item_id.rsplit("_", 1)[1]: str(i.amount) for i in result.pay_items}
    assert (paid["inail"], paid["intg"]) == ("118.09", "25.74")
