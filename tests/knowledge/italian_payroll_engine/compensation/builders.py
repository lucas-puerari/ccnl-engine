"""A month of a domestic worker run through the public engine."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    NoPensionFund,
    PensionFundEnrolment,
    PeriodState,
    Permanent,
    SeniorityFact,
    ServiceLodging,
    SharedWeeklyHours,
    WeeklyHours,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.inputs import TfrFundBalance

_ENGINE = PayrollEngine.bundled()
#: Full-time week of each domestic CCNL (art. 14 cc. 1-2).
_WEEK = {
    "lavoro-domestico-convivente": Decimal(54),
    "lavoro-domestico-convivente-orario-ridotto": Decimal(30),
    "lavoro-domestico-non-convivente": Decimal(40),
}


def domestic_month(
    ccnl_id: str,
    level: str,
    month: int,
    *events: WorkEvent,
    year: int = 2026,
    weekly_hours: Decimal | None = None,
    period: EmploymentPeriod | None = None,
    seniority: SeniorityFact | None = None,
    roles: frozenset[str] | None = None,
    run: PayrollRun | None = None,
    job_hours: Decimal | None = None,
    paid_hours: Decimal | None = None,
    lodging: ServiceLodging | None = None,
    tfr_fund: TfrFundBalance | None = None,
    opening: PeriodState | None = None,
    pension_fund: PensionFundEnrolment | None = None,
) -> PeriodResult:
    """Return the run of ``month`` of a domestic worker, full time by default.

    ``job_hours`` are those of a job the worker shares, ``paid_hours`` the
    hours of the month the contributions are paid on, all by default;
    ``opening`` is the closing state of the run before, ``pension_fund`` the
    fund the worker joined, none by default.

    Returns:
        The period result of ``run``, the regular one by default, with
        ``events``.
    """
    week = weekly_hours or _WEEK[ccnl_id]
    hours = (
        WeeklyHours(week) if job_hours is None else SharedWeeklyHours(week, job_hours)
    )
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(year=year, month=month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                weekly_hours=hours,
                contract_type=Permanent(),
                employment_period=period,
                seniority=seniority,
                roles=roles,
                service_lodging=lodging,
                tfr_fund=tfr_fund,
                pension_fund=pension_fund or NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            opening_state=opening or PeriodState.zero(),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(
                    week * 52 / 12 if paid_hours is None else paid_hours
                ),
                events=events,
            ),
        )
    )
