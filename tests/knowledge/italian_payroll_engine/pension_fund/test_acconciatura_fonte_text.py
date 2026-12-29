"""Acconciatura art. 67 of 2011 (PDF p. 54): Fon.Te., 1% of each side.

"- 1% a carico del lavoratore; - 1% a carico dell'impresa", on the "retribuzione
tabellare".  By hand, level 3 in March 2026: 1% x 1,472.00 = 14.72 from each; a new hire
of level 1, 17.00.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")


@pytest.mark.parametrize(
    ("level", "each", "solidarity"),
    [("3", "14.72", "1.47"), ("1", "17.00", "1.70")],
    ids=["three", "one"],
)
def test_one_per_cent_of_each_side(level: str, each: str, solidarity: str) -> None:
    """The worker and the firm pay the same; the firm 10% more to INPS."""
    result = member_run(
        "acconciatura-estetica-confartigianato",
        level,
        ("FONTE", "0.01"),
        3,
        None,
        category=WorkerCategory.OPERAIO,
    )

    assert posted(result) == shares(each, each, solidarity)
