"""Terziario Confesercenti, the apprentices of the revisione legale.

Annexed protocol (text of 27 February 2026, pp. 314-316), arts. 2 and 5: 24
months with a master's degree, "al livello 3° durante tutto il periodo di
apprendistato"; 36 with a three-year degree, "al livello 4° durante i primi 18
mesi e al livello 3° durante i successivi 18 mesi"; at the end "al 2° livello".
Paga base of March 2026: IV 1,257.46, III 1,453.94, II 1,701.04.

Art. 5: "In caso di malattia, sarà riconosciuto all'apprendista il medesimo
trattamento economico previsto per i lavoratori qualificati".  Ill from Monday 2
to Wednesday 4 March, the first illness of the year, at level III: the whole pay
of the three days (art. 191), 3 x (1,453.94 + 527.90) / 26 = 228.67, where art.
55 pays the other apprentices 60%, 137.20.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"


def _hired(months: int) -> EmploymentPeriod:
    """Give the employment ``months`` whole months on 1 March 2026.

    Returns:
        The open-ended employment.
    """
    year, month = divmod(2026 * 12 + 2 - months, 12)
    return EmploymentPeriod(date(year, month + 1, 1), None)


@pytest.mark.parametrize(
    ("track", "months", "pay"),
    [
        ("revisione_legale_24_mesi", 0, "1453.94"),
        ("revisione_legale_24_mesi", 23, "1453.94"),
        ("revisione_legale_24_mesi", 24, "1701.04"),
        ("revisione_legale_36_mesi", 17, "1257.46"),
        ("revisione_legale_36_mesi", 18, "1453.94"),
    ],
    ids=[
        "audit-2-years-0",
        "audit-2-years-23",
        "audit-2-years-end",
        "audit-3-years-17",
        "audit-3-years-18",
    ],
)
def test_the_levels(track: str, months: int, pay: str) -> None:
    """The third level for two years, or the fourth and then the third."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="II",
        contract_type=Apprentice(months, track=track, suspension_days=()),
        employment_period=_hired(months),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]


@pytest.mark.parametrize(
    ("track", "paid"),
    [("revisione_legale_36_mesi", "228.67"), ("standard", "137.20")],
    ids=["audit", "general"],
)
def test_the_sickness(track: str, paid: str) -> None:
    """The first three days at 100%, and at 60% on the general track."""
    result = commercio_run(
        SicknessEpisode("w", date(2026, 3, 2), date(2026, 3, 4)),
        ccnl_id=_CCNL,
        level_code="II",
        contract_type=Apprentice(20, track=track, suspension_days=()),
        employment_period=_hired(20),
    )

    assert amounts(result, "2026-03-regular_evt0_crnz") == [Decimal(paid)]
