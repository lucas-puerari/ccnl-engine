"""2014 art. 17 p. 17 and 2022 renewal p. 2 (craft accord of 2021).

The 2022 bilateral EAR is EUR 30 monthly on 13 pays instead of EBNA:
EUR 30 at 40 hours, EUR 15 at 20 hours and EUR 21 at the 70% first
semester of a wood D apprentice. SAN.ARTI. is held constant in each pair.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _difference(*, hours: int = 40, apprentice: bool = False) -> Decimal:
    def gross(enrolled: bool) -> Decimal:
        return commercio_run(
            month=1,
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector="legno",
                contractual_funds=frozenset(
                    {"sanarti", "ebna"} if enrolled else {"sanarti"}
                ),
            ),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="D",
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=(
                Apprentice(0, track="gruppo_2_legno") if apprentice else Permanent()
            ),
        ).period_gross

    return gross(False) - gross(True)


def test_full_time_bilateral_alternative() -> None:
    """The unenrolled full-time worker receives EUR 30 monthly."""
    assert _difference() == Decimal(30)


def test_part_time_bilateral_alternative() -> None:
    """Art. 17 p. 17 halves EUR 30 at twenty of forty hours."""
    assert _difference(hours=20) == Decimal(15)


def test_apprentice_bilateral_alternative() -> None:
    """Art. 17 p. 17 pays 70% of EUR 30 in the first semester."""
    assert _difference(apprentice=True) == Decimal(21)
