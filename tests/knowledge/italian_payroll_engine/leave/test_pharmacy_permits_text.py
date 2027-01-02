"""Private pharmacies, permits and holidays left: arts. 23, 24, 29 and 79.

CCNL of 7 September 2021, PDF pp. 15-17 and 29.  Art. 24: 32 hours for the abolished
holidays and 40 more; those "non fruiti entro l'anno di maturazione decadranno e saranno
pagati con la retribuzione di fatto", or taken by 30 June.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    PayrollEngine,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    EMPLOYER,
    RURAL,
    STEPPED,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
    total,
)


def _december(ccnl: str, *, carried: bool) -> Decimal:
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=pharmacist(ccnl, hired=date(2018, 1, 1)),
            employer=replace(EMPLOYER, permit_carryover=carried),
            periods={},
        )
    )
    (december,) = (
        r
        for r in year.period_results
        if r.run is not None and r.run.run_id == "2026-12-regular"
    )
    return total(december, "leave_rol", "leave_ex_festivita")


@both("676.44", "659.52")
def test_the_permits_of_the_year_are_paid_in_december(
    ccnl: str, amount: Decimal
) -> None:
    """Four increments, 1,625.35 / 173 x 72 hours; nothing when carried to June."""
    assert _december(ccnl, carried=False) == amount
    assert _december(ccnl, carried=True) == 0


@pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)
@pytest.mark.parametrize("reason", ["disciplinary_suspension", "unjustified_absence"])
def test_a_holiday_in_a_suspension_is_not_paid(ccnl: str, reason: str) -> None:
    """Art. 23: "Nulla è dovuto" for 1 November 2026, a Sunday, and 4 November."""
    absence = AbsenceEvent(
        date(2026, 11, 1), Decimal(40), end_date=date(2026, 11, 7), reason=reason
    )
    worked = pharmacy_run(pharmacist(ccnl), 11)
    suspended = pharmacy_run(pharmacist(ccnl), 11, absence)

    assert total(worked, "sunday_holiday") > 0
    assert total(suspended, "sunday_holiday") == 0


@both("118.67", "115.54")
def test_two_holidays_of_november_fall_on_the_same_sunday(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 23: 1 November and 4 November, moved to it: two times 1/26 of the pay."""
    result = pharmacy_run(pharmacist(ccnl), 11)

    assert total(result, "sunday_holiday") == amount


@pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)
def test_the_fourth_of_october_is_not_in_the_list(ccnl: str) -> None:
    """Art. 23 names twelve holidays and 4 November: a closed list."""
    assert total(pharmacy_run(pharmacist(ccnl), 10), "sunday_holiday") == 0


@both("3143.16", "3061.14")
def test_the_leave_paid_at_the_end_is_out_of_the_tfr(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 79: "l'indennità sostitutiva di ferie, di cui all'art. 29".

    Base of March at level 4 with one increment: the month 1,563.40, 3 / 12 of the
    13th 390.85, 9 / 12 of the 14th 1,164.81 and the permits 24.10, without the
    ferie; in a rural pharmacy 1,522.71 + 380.67 + 1,134.29 + 23.47.
    """
    worker = replace(
        pharmacist(ccnl, hired=STEPPED),
        employment_period=EmploymentPeriod(
            STEPPED,
            date(2026, 3, 31),
            TerminationCause.RESIGNATION,
            just_cause=False,
        ),
    )
    result = pharmacy_run(worker, 3)

    assert total(result, "leave_ferie") > 0
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    assert tfr.inputs["base"] == amount
