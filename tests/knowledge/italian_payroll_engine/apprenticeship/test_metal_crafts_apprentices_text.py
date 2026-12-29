"""Area Meccanica artigianato, art. 27: the pay of the apprentices by sector.

EBNA print of 2026, pp. 139-142.  Five years by six months: "70% 70% 75% 78% 80% 85%
88% 92% 100% 100%" for both groups; impiegati three years, "70% 70% 75% 80% 85% 90%".
Restauro, point 9 bis: level 2 "80% 80% 85% 85% 90% 90% 95% 95% 100% 100%", levels 3
to 5 as the others, "addetti all'amministrazione o ai servizi" three years.
The share is of the minimum of the level of destination, March 2026.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")


@pytest.mark.parametrize(
    ("sector", "level", "track", "months", "pay"),
    [
        ("metalmeccanica", "4", "operai", 5, "1159.89"),
        ("metalmeccanica", "4", "operai", 13, "1242.74"),
        ("metalmeccanica", "4", "impiegati", 20, "1325.58"),
        ("orafi", "3", "operai", 43, "1624.42"),
        ("odontotecnica", "1S", "operai", 20, "1694.47"),
        ("restauro", "2", None, 6, "1591.50"),
        ("restauro", "2", None, 18, "1690.96"),
        ("restauro", "3", None, 20, "1441.98"),
        ("restauro", "4", "restauro_livelli_3_5", 20, "1422.37"),
        ("restauro", "4", "restauro_amministrazione", 20, "1458.84"),
    ],
)
def test_the_share_of_the_half_year(
    sector: str, level: str, track: str | None, months: int, pay: str
) -> None:
    """The months elapsed set the share of the minimum."""
    result = crafts_run(
        sector=sector,
        level=level,
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(months_elapsed=months, track=track),
    )
    assert posted(result)["base_salary"] == Decimal(pay)


@pytest.mark.parametrize(
    ("sector", "level"),
    [("restauro", "1"), ("orafi", "6"), ("metalmeccanica", "6")],
)
def test_a_level_with_no_apprentices(sector: str, level: str) -> None:
    """No row of the tables ends at the sixth level, nor at the first of Restauro."""
    with pytest.raises(OutOfScopeError):
        crafts_run(
            sector=sector,
            level=level,
            category=WorkerCategory.IMPIEGATO,
            contract_type=Apprentice(months_elapsed=6),
        )
