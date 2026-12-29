"""A hire cohort of the employers of the legacy section alone.

Logistica art. 24, norma transitoria "per i magazzini generali": the impiegati
in service on 1 April 1975.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory

_LAST = date(1975, 4, 1)


@pytest.mark.parametrize(
    ("hired_on", "legacy", "held"),
    [
        (_LAST, True, True),
        (_LAST, False, False),
        (_LAST, None, False),
        (None, True, None),
        (None, False, False),
    ],
    ids=["warehouses", "in-force", "unstated", "no-hire-day", "no-hire-day-in-force"],
)
def test_the_section_of_the_employer(
    hired_on: date | None, legacy: bool | None, held: bool | None
) -> None:
    """An unstated section is the one in force: no worker is asked the hire day."""
    work = load_ccnl("logistica-trasporto-confetra").work_rules
    assert work is not None
    (cohort,) = work.hire_cohorts
    category = WorkerCategory.IMPIEGATO
    found = cohort.holds(hired_on, None, None, category, legacy_section=legacy)
    assert found is held
    general = cohort.model_copy(update={"legacy_section": False})
    asked = None if hired_on is None else True
    found = general.holds(hired_on, None, None, category, legacy_section=legacy)
    assert found is asked
