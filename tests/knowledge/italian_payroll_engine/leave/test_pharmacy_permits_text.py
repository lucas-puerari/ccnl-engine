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
    Employment,
    Headcount,
    PayrollEngine,
    PeriodResult,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveBucket,
    LeaveTakenEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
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

_EACH = pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)


def _december(ccnl: str, *, carried: bool) -> Decimal:
    worker = pharmacist(ccnl, hired=date(2018, 1, 1))
    return total(
        _last_month(worker, carried=carried), "leave_rol", "leave_ex_festivita"
    )


def _last_month(worker: Employment, *, carried: bool = False) -> PeriodResult:
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=worker,
            employer=replace(EMPLOYER, permit_carryover=carried),
            periods={},
        )
    )
    (december,) = (
        r
        for r in year.period_results
        if r.run is not None and r.run.run_id == "2026-12-regular"
    )
    return december


@both("356.71", "347.30")
def test_the_service_in_other_pharmacies_counts_for_the_permits(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 24 (p. 16): "il servizio prestato presso altre Farmacie" is counted.

    Hired on 1 January 2026 by a firm of 10: the 40 hours start at half after three
    years and are whole after six.  With six years elsewhere the unused hours of 2026
    are 40 x 1,542.75 / 173 = 356.71; without them, none.  The increments of art. 53
    (p. 23) count "la stessa farmacia" only, so none is paid in both cases.
    """
    hired = date(2026, 1, 1)
    new = pharmacist(ccnl, hired=hired)
    records = SenioritySource.EMPLOYER_RECORDS
    known = replace(
        new, seniority=SeniorityFact(72, hired, records, step_months_adjustment=-72)
    )
    first, later = _last_month(new), _last_month(known)

    assert total(first, "leave_rol") == 0
    assert total(later, "leave_rol") == amount
    assert total(first, "seniority") == total(later, "seniority") == 0


@both("676.44", "659.52")
def test_the_permits_of_the_year_are_paid_in_december(
    ccnl: str, amount: Decimal
) -> None:
    """Four increments, 1,625.35 / 173 x 72 hours; nothing when carried to June."""
    assert _december(ccnl, carried=False) == amount
    assert _december(ccnl, carried=True) == 0


@_EACH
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


@_EACH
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


@_EACH
@pytest.mark.parametrize(
    ("heads", "hired", "rol"),
    [
        (10, date(2024, 1, 1), 0),
        (10, date(2022, 11, 1), 20),
        (41, date(2024, 1, 1), 40),
        (10, date(2021, 10, 1), 40),
    ],
    ids=["small", "small-after-3-years", "over-40", "hired-before-november-2021"],
)
def test_the_forty_hours_of_a_small_pharmacy(
    ccnl: str, heads: int, hired: date, rol: int
) -> None:
    """Art. 24 (p. 16): "50%, decorsi tre anni dall'assunzione"; 100% after six.

    Up to 40 employees and for a hire from 1 November 2021 only; the 32 hours of the
    abolished holidays and the 26 days of ferie (art. 26) are whole for everyone.
    """
    employer = replace(EMPLOYER, headcount=Headcount(heads))
    result = pharmacy_run(pharmacist(ccnl, hired=hired), 3, employer=employer)
    accrued = {b.bucket: b.accrued * 12 for b in result.leave_balances}

    assert accrued[LeaveBucket.FERIE] == 26
    assert accrued[LeaveBucket.EX_FESTIVITA] == 32
    assert accrued.get(LeaveBucket.ROL, Decimal(0)) == rol


@both("1542.75", "1502.06")
def test_the_ferie_have_the_pay_of_work(ccnl: str, amount: Decimal) -> None:
    """Art. 28: "la retribuzione di fatto percepita in servizio"."""
    days = LeaveTakenEvent(date(2026, 3, 2), LeaveBucket.FERIE, Decimal(6))
    result = pharmacy_run(pharmacist(ccnl), 3, days)

    assert result.period_gross == amount
    assert result.unpaid_absence_deduction == 0


@both("200.00", "200.00")
def test_a_recall_from_the_ferie_refunds_the_journey(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 30: "rimborso delle spese sostenute" for the return, 200.00 on paper."""
    journey = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        mileage_reimbursement=Decimal(200),
    )
    worked = pharmacy_run(pharmacist(ccnl), 3)
    recalled = pharmacy_run(pharmacist(ccnl), 3, journey)

    assert recalled.period_net - worked.period_net == amount
