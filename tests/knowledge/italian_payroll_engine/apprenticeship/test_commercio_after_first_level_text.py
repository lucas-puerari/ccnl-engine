"""Commercio Confcommercio art. 70 c. 2, after a first-level apprenticeship.

"In caso di prosecuzione come ordinario rapporto di lavoro subordinato a tempo
indeterminato, il livello di inquadramento sarà di 1 livello inferiore
rispetto a quello in cui è inquadrata la mansione professionale per cui è
stato svolto l'apprendistato, per un periodo di 12 mesi" (2026 text, PDF p.
85).

The worker is classified there: the employer states the level, V for a job of
level IV during the 12 months and IV after.  A permanent worker of 2026 with
no scatto earns 1,136.07 + 521.94 = 1,658.01 in the first and 1,257.46 + 524.22
= 1,781.68 after.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "month", "gross"),
    [("5", 6, "1658.01"), ("4", 7, "1781.68")],
    ids=["within-12-months", "after"],
)
def test_the_level_of_the_twelve_months(level: str, month: int, gross: str) -> None:
    """The continuation from 1 July 2025: V up to June 2026, then IV."""
    result = commercio_run(
        month=month,
        level_code=level,
        employment_period=EmploymentPeriod(date(2024, 7, 1), None),
    )

    assert result.period_gross == Decimal(gross)
