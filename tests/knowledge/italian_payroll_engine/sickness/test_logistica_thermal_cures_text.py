"""Logistica: the thermal cures of art. 63 E, by hand.

Testo unico of 25 September 2025, p. 89: one cycle a year, two weeks at most, "per
ogni giornata di assenza il trattamento economico di malattia di cui al comma 12
[...] nella misura del 90% della retribuzione".

Staff, level 3, June 2026, an absence of ten working days from 8 to 21 June: a day is
(1,916.84 + 30.00) / 22 = 88.492727 and ten are 884.93.  Three days at 90% are 238.93,
seven 557.50; of these 366.54 are INPS after the contribution of the worker, and
190.97 the employer.  As an illness the days are paid whole: 265.48 and 252.91, so
the cure is 88.49 less, a tenth of the ten days.  Where INPS pays nothing the
employer pays its part: 557.50 less seven days at 50%, 309.72, is 247.78.
Drivers, level C3: (1,971.61 + 50.00) / 22 = 91.891364; 248.11 for the three days,
and 578.92 less 372.99 is 205.93.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import InpsSicknessBase, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 2)
_STAFF = "logistica-trasporto-confetra"
_DRIVER = "logistica-trasporto-confetra-viaggiante"


def _run(
    ccnl_id: str, *, thermal_cure: bool = False, inps_recognized: bool = True
) -> PeriodResult:
    """Run June 2026 with an absence from Monday 8 to Sunday 21.

    Returns:
        The result.
    """
    episode = SicknessEpisode(
        "C1",
        date(2026, 6, 8),
        date(2026, 6, 21),
        prior_worked_days=300,
        inps_base=InpsSicknessBase(Decimal("2000.00"), Decimal(0), paid_days=26),
        hospital_stays=(),
        has_dependants=True,
        convalescence=(),
        serious_illness=False,
        short_absence_exempt=False,
        thermal_cure=thermal_cure,
        inps_recognized=inps_recognized,
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="3" if ccnl_id == _STAFF else "C3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
            facts=PeriodFacts(events=(episode,)),
            opening_state=fresh_tax_year(2026),
        )
    )


def _paid(
    ccnl_id: str, *, thermal_cure: bool = False, inps_recognized: bool = True
) -> tuple[str, str]:
    """Return what the employer pays of the absence.

    Returns:
        The first three days, and its part of the others.
    """
    items = {
        i.item_id.rsplit("_", 1)[1]: str(i.amount)
        for i in _run(
            ccnl_id, thermal_cure=thermal_cure, inps_recognized=inps_recognized
        ).pay_items
    }
    return items["crnz"], items["intg"]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_cure_of_the_staff() -> None:
    """Level 3."""
    assert _paid(_STAFF, thermal_cure=True) == ("238.93", "190.97")
    assert _paid(_STAFF) == ("265.48", "252.91")
    assert _paid(_STAFF, thermal_cure=True, inps_recognized=False) == (
        "238.93",
        "247.78",
    )


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_cure_of_the_driver() -> None:
    """Level C3."""
    assert _paid(_DRIVER, thermal_cure=True) == ("248.11", "205.93")


def test_the_cure_is_no_illness_of_the_counts() -> None:
    """The closing state records the illness, not the cure."""
    recorded = [
        len(_run(_STAFF, thermal_cure=cure).closing_state.accrual.sickness_episodes)
        for cure in (False, True)
    ]
    assert recorded == [1, 0]
