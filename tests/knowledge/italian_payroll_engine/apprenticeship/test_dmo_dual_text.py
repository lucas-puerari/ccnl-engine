"""DMO art. 61 bis: the apprentices of the first and of the third level.

Testo Unico of 29 September 2025, PDF p. 27.  First level: the hours at the employer
beyond the training plan at "Primo e secondo anno: 50%; - Terzo anno: 65%; -
Eventuale quarto anno: 70%" of the qualified worker; the training at the employer at
10% and the school hours at nothing (arts. 43 c. 7 and 45 c. 3 D.Lgs. 81/2015).
Third level: "2 livelli inferiori" for the first half and "1 livello inferiore" for
the second.

Level IV in March 2026, 1,257.46 of minimo, 60 school, 20 training and 80 work
hours: (80 x 0.50 + 20 x 0.10) / 160 = 0.2625, 330.08; the third year (80 x 0.65 +
2) / 160 = 0.3375, 424.39; the fourth (56 + 2) / 160 = 0.3625, 455.83.  Third level,
a programme of 24 months: the minimo of level VI, 1,019.94, then of V, 1,136.07, on
(80 + 2) / 160 = 0.5125: 522.72 and 582.24.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_HOURS = DualHours(Decimal(60), Decimal(20), Decimal(80))
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL


@pytest.mark.parametrize(
    ("programme", "months", "total", "minimo"),
    [
        (_FIRST, 0, 48, "330.08"),
        (_FIRST, 23, 48, "330.08"),
        (_FIRST, 24, 48, "424.39"),
        (_FIRST, 36, 48, "455.83"),
        (_THIRD, 11, 24, "522.72"),
        (_THIRD, 12, 24, "582.24"),
    ],
    ids=["first", "second", "third", "fourth", "third-level", "third-level-half"],
)
def test_the_pay_of_the_hours_at_the_employer(
    programme: ApprenticeshipProgramme, months: int, total: int, minimo: str
) -> None:
    """The minimo of the month, by year and by half."""
    result = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="IV",
        contract_type=Apprentice(
            months,
            programme=programme,
            hours=_HOURS,
            programme_months=total,
        ),
        employment_period=EmploymentPeriod(date(2023, 1, 1)),
    )

    assert amounts(result, "base_salary") == [Decimal(minimo)]
