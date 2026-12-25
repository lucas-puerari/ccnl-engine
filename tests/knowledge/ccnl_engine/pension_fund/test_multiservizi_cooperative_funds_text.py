"""Multiservizi art. 54 (PDF pp. 67-68, 86): the funds of the cooperatives.

1% each of the "minimo tabellare e indennità di contingenza 1/1/2001" of the
level: 12.23 at the quadri, 10.90 at level 6, 9.77 at level 5, 8.93 at level 2.
Fondapi for the Confapi firms, Previdenza Cooperativa for the cooperatives.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.multiservizi_cases import COOP
from tests.knowledge.ccnl_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

pytestmark = pytest.mark.census("multiservizi-cooperative-confapi")


@pytest.mark.parametrize(
    ("level", "share", "solidarity"),
    [
        ("Q", "12.23", "1.22"),
        ("7", "12.23", "1.22"),
        ("6", "10.90", "1.09"),
        ("5", "9.77", "0.98"),
        ("4par125", "9.53", "0.95"),
        ("4", "9.58", "0.96"),
        ("3", "9.20", "0.92"),
        ("2par115", "9.13", "0.91"),
        ("2", "8.93", "0.89"),
        ("1", "8.71", "0.87"),
    ],
)
@pytest.mark.parametrize("fund", ["FONDAPI", "PREVIDENZA_COOPERATIVA"])
def test_the_funds_on_the_bases_of_2001(
    fund: str, level: str, share: str, solidarity: str
) -> None:
    """The same amount each month, whatever the pay of today."""
    category = {"Q": WorkerCategory.QUADRO, "7": WorkerCategory.IMPIEGATO}.get(
        level, WorkerCategory.OPERAIO
    )
    run = member_run(
        COOP, level, (fund, "0.01"), 9, date(2026, 1, 1), category=category
    )

    assert posted(run) == shares(share, share, solidarity)
