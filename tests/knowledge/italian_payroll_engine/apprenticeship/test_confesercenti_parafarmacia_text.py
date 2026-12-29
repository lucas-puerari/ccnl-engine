"""Terziario Confesercenti: the apprentice farmacista di parafarmacia.

Agreement of 31 October 2024 (text of 27 February 2026, p. 255): "dal 1°
novembre 2024 [...] in deroga a quanto previsto dall'art. 54 del vigente CCNL
TDS [...] il livello di inquadramento professionale e il conseguente
trattamento economico saranno, per tutta la durata dei 36 mesi, quelli del
secondo livello".

March 2026: the paga base of level II is 1,701.04 and of level IV, two below it,
1,257.46.  The
farmacista is paid the first from the first month, the other apprentices to
level II the second for eighteen months.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


@pytest.mark.census("terziario-confesercenti")
@pytest.mark.parametrize(
    ("track", "months", "pay"),
    [
        ("farmacista_parafarmacia", 5, "1701.04"),
        ("farmacista_parafarmacia", 35, "1701.04"),
        ("standard", 5, "1257.46"),
    ],
    ids=["first-half", "second-half", "other-apprentice"],
)
def test_the_farmacista_is_paid_at_the_second_level(
    track: str, months: int, pay: str
) -> None:
    """No under-classification for the whole 36 months."""
    result = commercio_run(
        ccnl_id="terziario-confesercenti",
        level_code="II",
        employment_period=EmploymentPeriod(date(2025, 10, 1)),
        contract_type=Apprentice(months_elapsed=months, track=track),
    )

    assert amounts(result, "base_salary") == [Decimal(pay)]
