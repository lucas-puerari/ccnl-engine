"""What the days of an unpaid absence take off the TFR base.

Termali level 6, July 2026, hired in 2015: 1,426.73 a month, of which 10.32
of the EDR that art. 43 II keeps out of the TFR: the base of a full month is
1,416.41.  An hour is a 173.33rd: 5 days of 8 hours are 329.25, of which
329.25 x 10.32 / 1,426.73 = 2.38 are of the EDR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.events import AbsenceEvent, ParentalLeaveEvent, WorkEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_D = Decimal
_HIRED = date(2015, 1, 1)
_TERMALI = "aziende-termali-federterme"


def _absence(rate: str | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 7, 6),
        _D(40),
        end_date=date(2026, 7, 10),
        working_days=5,
        suspends_accrual=False,
        no_pay_due=False,
        hourly_rate=None if rate is None else _D(rate),
    )


_PARENTAL = ParentalLeaveEvent(
    started_on=date(2026, 7, 6),
    ended_on=date(2026, 7, 10),
    child_born_on=date(2020, 1, 1),
    taken=ParentalLeaveTaken(90, 90, 90),
    individual_income=_D(50000),
)


def _run(*events: WorkEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            facts=PeriodFacts(events=events),
            employment=Employment(
                ccnl_id=_TERMALI,
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                category=WorkerCategory.OPERAIO,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )


@pytest.mark.parametrize(
    ("events", "deducted", "base"),
    [
        ((), "0", "1416.41"),
        ((_absence(),), "329.25", "1089.54"),
        ((_absence("10"),), "400.00", "1016.41"),
        ((_PARENTAL,), "329.25", "1089.54"),
    ],
)
def test_the_quota_leaves_the_base_but_for_the_edr(
    events: tuple[WorkEvent, ...], deducted: str, base: str
) -> None:
    """1,416.41 - 329.25 + 2.38 = 1,089.54; the caller's 400.00 leave whole.

    A parental leave past the indemnified months deducts the same days.
    """
    result = _run(*events)
    (tfr,) = [d for d in result.decisions if d.capability == "tfr"]
    assert result.unpaid_absence_deduction == _D(deducted)
    assert tfr.inputs["base"] == _D(base)
