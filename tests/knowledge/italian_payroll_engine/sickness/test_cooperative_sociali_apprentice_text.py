"""Cooperative sociali art. 28 M (p. 59): an apprentice ill in the probation.

"lo stesso trattamento del dipendente qualificato" applies "a decorrere dal
superamento del periodo di prova"; "Durante il periodo di prova [...]
l'apprendista avra diritto a percepire il solo trattamento INPS".

Apprentice operaio of level B, first months at 85% of 1,436.79 = 1,221.27,
ill from Monday 2 to Friday 13 March 2026: eleven days of 26, 516.69.  INPS
pays half from the fourth day, eight days, 187.89.  Past the probation the
firm brings the eleven days to 100%: 516.69 - 187.89 = 328.80.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    OPERAIO,
    paid,
    run,
)

pytestmark = pytest.mark.census("cooperative-sociali")

_ILL = SicknessEpisode(
    "march",
    date(2026, 3, 2),
    date(2026, 3, 13),
    has_dependants=True,
    hospital_stays=(),
)


@pytest.mark.parametrize(
    ("until", "firm"),
    [(date(2026, 3, 31), "0"), (date(2026, 2, 28), "328.80")],
    ids=["in-probation", "past-probation"],
)
def test_the_apprentice_has_the_firm_share_after_the_probation(
    until: date, firm: str
) -> None:
    """INPS pays the same either way."""
    month = run(
        3,
        _ILL,
        ccnl="cooperative-sociali",
        level="B",
        category=OPERAIO,
        apprentice=Apprentice(months_elapsed=1),
        hired=date(2026, 2, 2),
        probation_until=until,
    )

    assert paid(month, "_abs") == Decimal("516.69")
    assert paid(month, "_inps") == Decimal("187.89")
    assert paid(month, "_crnz") + paid(month, "_intg") == Decimal(firm)
