"""Area Tessile/Moda artigianato, art. 67: increments of the occhialeria, promotions.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 88-89):

- occhialeria, five biennial increments: 6 21.69, 5 18.59, 4 16.53, 3 14.46,
  2 13.43, 1 12.39; the other sectors of the area have four, level 6 12.91;
- a change of level keeps "in cifra l'importo maturato" and brings later
  increments of the new level "fino a concorrenza con l'importo massimo", in the
  occhialeria "fino a raggiungere l'importo corrispondente a 5 aumenti".

Art. 68 point 14 (p. 96): 6.00 for an apprentice from 1 January 2025; 5.16 stays
only to the apprentices in service on 16 July 2024 of the other four sectors.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "tessile-moda-artigianato-confartigianato"
pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")


def _increments(
    month: int,
    hired: date,
    *,
    subsector: str | None,
    promoted: date | None = None,
    **employment: object,
) -> str:
    """Return the increments paid in a month of 2026.

    Returns:
        The amount of the pay item.
    """
    seniority = SeniorityFact(
        months=0,
        as_of=hired,
        source=SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(promoted, "3") if promoted else None,
    )
    result = run(
        "regular",
        month,
        ccnl=_AGREEMENT,
        hired=hired,
        employment={
            "category": WorkerCategory.OPERAIO,
            "seniority": seniority,
            **employment,
        },
        employer={"subsector": subsector},
    )
    return str(amount(result, f"seniority_2026-{month:02d}-regular"))


@pytest.mark.parametrize(
    ("level", "paid"),
    [
        ("6", "108.45"),
        ("5", "92.95"),
        ("4", "82.65"),
        ("3", "72.30"),
        ("2", "67.15"),
        ("1", "61.95"),
    ],
)
def test_five_increments_of_the_eyewear_sector(level: str, paid: str) -> None:
    """Hired on 1 January 2010: five times the amount of the level."""
    hired = date(2010, 1, 1)
    assert _increments(3, hired, subsector="occhialeria", level_code=level) == paid


@pytest.mark.parametrize(
    ("subsector", "hired", "promoted", "paid"),
    [
        # Two at level 3 and the third, matured in September 2026, at level 4.
        (None, date(2020, 9, 1), date(2026, 3, 1), "25.82"),  # 16.52 + 9.30
        ("occhialeria", date(2020, 9, 1), date(2026, 3, 1), "45.45"),  # 28.92 + 16.53
        # All matured before the promotion: 4 x 8.26 and 5 x 14.46 kept.
        (None, date(2010, 1, 1), date(2026, 3, 1), "33.04"),
        ("occhialeria", date(2010, 1, 1), date(2026, 3, 1), "72.30"),
        # A biennium later the part left, up to 4 x 9.30 and 5 x 16.53.
        (None, date(2010, 1, 1), date(2024, 1, 1), "37.20"),
        ("occhialeria", date(2010, 1, 1), date(2024, 1, 1), "82.65"),
    ],
)
def test_a_promotion_keeps_the_amount_matured(
    subsector: str | None, hired: date, promoted: date, paid: str
) -> None:
    """From level 3 to level 4, the pay of September 2026."""
    found = _increments(9, hired, subsector=subsector, promoted=promoted)
    assert found == paid


def test_an_eyewear_apprentice_has_six_euro_whatever_the_hire() -> None:
    """In service on 16 July 2024: 6.00 in the occhialeria, 5.16 in the tessile."""
    hired = date(2024, 7, 16)
    contract = Apprentice(months_elapsed=26)
    found = [
        _increments(9, hired, subsector=subsector, contract_type=contract)
        for subsector in ("occhialeria", None)
    ]
    assert found == ["6.00", "5.16"]
