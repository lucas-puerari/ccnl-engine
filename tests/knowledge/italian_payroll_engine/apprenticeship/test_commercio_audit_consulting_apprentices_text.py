"""Commercio Confcommercio: apprentices of auditing and of consulting.

Annexed protocols (2026 text, PDF pp. 461-463 and 469-471), arts. 2 and 5 of
each: 24 months with a master's degree, "al livello 3° durante tutto il periodo
di apprendistato"; 36 with a three-year degree, "al livello 4° durante i primi
18 mesi e al livello 3° durante i successivi 18 mesi"; at the end "al 2°
livello".  Minimi of March 2026: level 4 1,257.46, level 3 1,453.94, level 2
1,701.04.

Auditing, art. 5: "In caso di malattia, sarà riconosciuto all'apprendista il
medesimo trattamento economico previsto per i lavoratori qualificati".  Ill from
Monday 2 to Wednesday 4 March, the first illness of the year, the apprentice of
auditing at level 3 has the whole pay of the three days (art. 191), where art.
55 pays the other apprentices 60%: 3 x (1,453.94 + 527.90) / 26 = 228.67, and
137.20.  Ill until 13 March, the eight days from the fourth (a week of six) are
topped up to 75% of the net pay for the apprentice of auditing, and left to INPS
for the others: 609.80 x 0.75 = 457.35, less the 304.90 of INPS grossed up by
the 6.4067% the apprentice pays (5.84, FIS 0.2667, CIGS 0.30), 325.77.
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

pytestmark = pytest.mark.census("commercio-confcommercio")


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
        ("consulenza_24_mesi", 0, "1453.94"),
        ("consulenza_24_mesi", 24, "1701.04"),
    ],
    ids=[
        "audit-2-years-0",
        "audit-2-years-23",
        "audit-2-years-end",
        "audit-3-years-17",
        "audit-3-years-18",
        "consulting-2-years-0",
        "consulting-2-years-end",
    ],
)
def test_the_levels_of_the_two_protocols(track: str, months: int, pay: str) -> None:
    """The third level for two years, or the fourth and then the third."""
    result = commercio_run(
        level_code="2",
        contract_type=Apprentice(months, track=track, suspension_days=()),
        employment_period=_hired(months),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]


@pytest.mark.parametrize(
    ("track", "paid"),
    [("revisione_legale_36_mesi", "228.67"), ("livelli_2_5", "137.20")],
    ids=["audit", "general"],
)
def test_the_sickness_of_the_audit_apprentice(track: str, paid: str) -> None:
    """The first three days at 100%, and at 60% on the general track."""
    result = commercio_run(
        SicknessEpisode("w", date(2026, 3, 2), date(2026, 3, 4)),
        level_code="2",
        contract_type=Apprentice(20, track=track),
        employment_period=_hired(20),
    )

    assert amounts(result, "2026-03-regular_evt0_crnz") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("track", "paid"),
    [("revisione_legale_36_mesi", ["131.58"]), ("livelli_2_5", [])],
    ids=["audit", "general"],
)
def test_the_top_up_of_the_audit_apprentice(track: str, paid: list[str]) -> None:
    """The company tops up the days from the fourth on that track alone."""
    result = commercio_run(
        SicknessEpisode("w", date(2026, 3, 2), date(2026, 3, 13)),
        level_code="2",
        contract_type=Apprentice(20, track=track),
        employment_period=_hired(20),
    )

    top_up = amounts(result, "2026-03-regular_evt0_intg")

    assert top_up == [Decimal(a) for a in paid]
