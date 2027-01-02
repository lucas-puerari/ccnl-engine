"""The signed rail Art. 21 pay positions for the ordinary and special routes."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("trasporto-ferroviario-agens")
@pytest.mark.parametrize(
    ("level", "track", "months", "gross"),
    [
        ("B1", "standard_b1", 23, "2171.30"),
        ("B1", "standard_b1", 24, "2260.33"),
        ("B1", "certificate_b1", 0, "2260.33"),
        ("B1", "technical_administrative_degree_b1", 23, "2292.99"),
        ("D1", "standard_d1", 0, "1933.26"),
    ],
)
def test_art_21_positions(level: str, track: str, months: int, gross: str) -> None:
    """Minimum of June 2026 of the position, and its lowest professional pay.

    Art. 21 points 7 and 8 (p. 31), art. 72 (pp. 121-122): C 64.00, B 104.02, E
    22.00, for an apprentice whose figure is not stated.
    """
    year, month = divmod(2026 * 12 + 6 - months, 12)
    result = commercio_run(
        ccnl_id="trasporto-ferroviario-agens",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        month=7,
        employment_period=EmploymentPeriod(date(year, month + 1, 1)),
        contract_type=Apprentice(months, track=f"professional_{track}"),
    )
    assert result.period_gross == Decimal(gross)
