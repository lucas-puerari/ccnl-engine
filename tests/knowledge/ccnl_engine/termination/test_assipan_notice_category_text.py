"""Assipan art. 54 (PDF p. 66): the notice by category, at every level.

"di 30 giorni di calendario per il personale impiegatizio e di 15 giorni di
calendario per il restante personale".  Art. 23 (pp. 38-39) has clerical
jobs at the levels below II too: IIIB "aiuto contabile", IV "attività
amministrativa d'ufficio", V "dattilografo".
"""

from __future__ import annotations

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import TerminationCause

pytestmark = pytest.mark.census("panificazione-assipan")


@pytest.mark.parametrize(
    ("category", "days"),
    [(WorkerCategory.IMPIEGATO, 30), (WorkerCategory.OPERAIO, 15)],
    ids=["impiegati", "operai"],
)
def test_the_notice_goes_by_category_at_every_level(
    category: WorkerCategory, days: int
) -> None:
    """Thirty days for an impiegato and fifteen for an operaio, I to VI."""
    ccnl = load_ccnl("panificazione-assipan")
    assert ccnl.work_rules is not None
    notice = ccnl.work_rules.notice
    assert notice is not None

    got = {}
    for level in ccnl.levels:
        for cause in (TerminationCause.DISMISSAL, TerminationCause.RESIGNATION):
            for months in (0, 60, 240):
                band = notice.band(level.code, cause, months, category)
                assert band is not None
                got[level.code, cause, months] = (
                    band.months,
                    band.days,
                    band.working_days,
                )

    assert len(got) == 7 * 2 * 3
    assert set(got.values()) == {(0, days, False)}
