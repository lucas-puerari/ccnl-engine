"""Poste art. 21, pp. 50-55: the levels A1 and A2 are the quadri.

"Al personale appartenente al livello professionale A" the article gives the
indennità di funzione of the quadri (L. 190/1985).  So the level settles the
category: unstated, it is quadro, whom INPS does not insure for sickness, and
another category is refused.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("poste-italiane-k700")


@pytest.mark.parametrize("level", ["A1", "A2"])
def test_the_category_of_a_quadro(level: str) -> None:
    """The unstated category costs what the stated one does, with no notice."""
    stated, unstated = (
        run(
            "regular",
            9,
            ccnl="poste-italiane-k700",
            employment={"level_code": level, "category": category},
        )
        for category in (WorkerCategory.QUADRO, None)
    )
    assert unstated.contribution_breakdown == stated.contribution_breakdown
    assert not any(
        i.code == "employer_rate_category_assumed"
        for i in (*unstated.issues, *unstated.notices)
    )
    with pytest.raises(InvalidInputError, match="quadro"):
        run(
            "regular",
            9,
            ccnl="poste-italiane-k700",
            employment={"level_code": level, "category": WorkerCategory.IMPIEGATO},
        )
