"""Operai agricoli e florovivaisti: the pay of the apprentices.

R is the renewal of 28 May 2026, C the CCNL of 23 May 2022 (PDF pages).

- Allegato 10 art. 7 (C p. 121-126, R p. 62-63): the apprendista
  professionalizzante is hired in the area of the qualification.
- Allegato 11 (C p. 138-141): the first and the third level are paid a share of the
  retribution of the area for the hours of work, a tenth of that for the training in
  the firm ("calcolata su quella spettante per la prestazione lavorativa"), nothing
  for the hours of school.

Area 2, March 2026: 1,330.25 a month and 7.871302 an hour; 51.16 for San Giuseppe.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
    DualHours,
    EmploymentPeriod,
)
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    agri_run,
    posted,
)

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")

D = Decimal
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL
_THIRD = ApprenticeshipProgramme.THIRD_LEVEL
_HOURS = DualHours(school=D(69), company_training=D(20), work=D(80))
_HIRED = EmploymentPeriod(date(2025, 9, 1))


def test_the_professional_apprentice_is_paid_the_area() -> None:
    """1,330.25, whatever the month of the apprenticeship."""
    result = agri_run(
        contract_type=Apprentice(months_elapsed=6), employment_period=_HIRED
    )

    assert posted(result)["base_salary"] == D("1330.25")


@pytest.mark.parametrize(
    ("apprentice", "share"),
    [
        ({"track": "qualifica", "school_year": 2}, "0.45"),
        ({"track": "qualifica", "school_year": 3}, "0.55"),
        ({"track": "diploma", "school_year": 4}, "0.60"),
        ({"track": "diploma", "school_year": 5}, "0.70"),
        ({"track": "attivato_primo_anno", "school_year": 1}, "0.45"),
        ({"track": "corso_integrativo", "school_year": 1}, "0.60"),
        ({"track": "corso_integrativo", "school_year": 2}, "0.70"),
        ({"track": "diploma_o_certificato_annuale", "school_year": 1}, "0.70"),
        ({"programme": _THIRD, "programme_months": 12}, "0.80"),
        ({"programme": _THIRD, "programme_months": 24}, "0.70"),
    ],
)
def test_a_dual_apprentice(apprentice: dict[str, object], share: str) -> None:
    """80 hours of work at the share and 20 of training at a tenth of it: 82 in all."""
    contract = Apprentice(
        months_elapsed=6,
        hours=_HOURS,
        **{"programme": _FIRST, **apprentice},  # type: ignore[arg-type]
    )
    result = agri_run(contract_type=contract, employment_period=_HIRED)
    hours = 82 * D(share)

    assert posted(result)["base_salary"] == round(D("1330.25") / 169 * hours, 2)
