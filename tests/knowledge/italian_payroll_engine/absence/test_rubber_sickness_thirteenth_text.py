"""Signed base Art. 39 clarification c. 3, PDF p. 67, and Art. 25 p. 57.

The insurer sickness indemnity is integrated also against the 13th
month: three months of recognized sickness in March to May 2026 do
not reduce a level I worker's December extra month, EUR 1,614.73
minimum plus EUR 30 Annex 1 substitute bonus = EUR 1,644.73.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_insured_sickness_preserves_the_full_christmas_month() -> None:
    """The signed clarification includes the 13th in the insurer integration."""
    hired = date(2025, 1, 1)
    sickness = SicknessEpisode(
        "spring", date(2026, 3, 1), date(2026, 5, 31), inps_recognized=True
    )
    year = calculate_competence_year(
        year_plan(
            2026,
            "gomma-plastica-federazione-gomma-plastica",
            "I",
            events={3: (sickness,), 4: (sickness,), 5: (sickness,)},
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (christmas,) = [
        period
        for period in year.period_results
        if period.run is not None and period.run.run_kind.value == "thirteenth"
    ]
    assert christmas.period_gross == Decimal("1644.73")
