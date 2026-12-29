"""School teacher tabellare from signed 2025-2027 Table A2, p. 16."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from tests.knowledge.italian_payroll_engine.compensation import (
    test_istruzione_school_base_grid_text as grid,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")

# Table A2 p. 16: annual euros for 12 ordinary payments, plus the 13th.
# Bands in order: 0-8, 9-14, 15-20, 21-27, 28-34, 35+ years.
_TABLE = {
    "DOCENTE_INFANZIA_PRIMARIA": (
        ("23343.16", "25813.27", "27979.87", "30096.95", "32197.22", "33784.96"),
        ("23742.40", "26254.75", "28458.31", "30611.63", "32747.78", "34362.76"),
    ),
    "DOCENTE_DIPLOMATO_SECONDARIA": (
        ("23343.16", "25813.27", "27991.75", "31165.20", "33223.83", "34842.10"),
        ("23742.40", "26254.75", "28470.43", "31698.12", "33792.03", "35438.02"),
    ),
    "DOCENTE_SECONDARIA": (
        ("25267.04", "28143.33", "30655.71", "33133.57", "35601.99", "37436.53"),
        ("25699.16", "28624.65", "31179.99", "33700.21", "36210.87", "38076.73"),
    ),
    "DOCENTE_LAUREATO_SECONDARIA_II": (
        ("25267.04", "28866.69", "31589.87", "35111.85", "37436.53", "39281.99"),
        ("25699.16", "29360.37", "32130.11", "35712.33", "38076.73", "39953.75"),
    ),
}


@pytest.mark.parametrize("level", list(_TABLE))
@pytest.mark.parametrize("years", [0, 9, 15, 21, 28, 35])
@pytest.mark.parametrize("year", [2026, 2027])
def test_every_teacher_fascia_at_current_effective_dates(
    level: str, years: int, year: int
) -> None:
    """Table A2 p. 16: each dated annual cell divided by 12, rounded to cents.

    For example a 2026 primary teacher at 0-8 receives 23,343.16 / 12
    = EUR 1,945.26; in 2027 23,742.40 / 12 = EUR 1,978.53.
    No separate A1 increase or historical equalisation is added.
    """
    annual = Decimal(_TABLE[level][year - 2026][(0, 9, 15, 21, 28, 35).index(years)])
    expected = (annual / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    assert grid._base(level, year, date(year - years, 1, 1)) == expected
