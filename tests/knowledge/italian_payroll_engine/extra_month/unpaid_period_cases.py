"""Years of 2026 with an absence without pay, for the clauses on the extra months.

April 2026 begins on a Wednesday and has 26 days from Monday to Saturday,
February 24 and July 27.  The caller does not state ``suspends_accrual``: the
words of the agreement decide.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

_HIRED = date(2024, 1, 1)
_ENGINE = PayrollEngine.bundled()


def absent(
    first: date, last: date, hours: int, *, suspends: bool | None = None
) -> AbsenceEvent:
    """Return an absence without pay.

    Returns:
        The absence, ``suspends_accrual`` not stated unless ``suspends`` is.
    """
    return AbsenceEvent(
        first,
        Decimal(hours),
        end_date=last,
        hourly_rate=Decimal(5),
        suspends_accrual=suspends,
        no_pay_due=False,
    )


#: Leaves of April: the whole month, to the 15th, to the 16th, a week, a day, an hour.
MONTH = absent(date(2026, 4, 1), date(2026, 4, 30), 168)
HALF = absent(date(2026, 4, 1), date(2026, 4, 15), 80)
TO_THE_16TH = absent(date(2026, 4, 1), date(2026, 4, 16), 88)
WEEK = absent(date(2026, 4, 13), date(2026, 4, 17), 40)
STRIKE = absent(date(2026, 4, 8), date(2026, 4, 8), 8)
HOUR = absent(date(2026, 4, 8), date(2026, 4, 8), 1)
#: A day of the shortest month and one of a month of 27 working days.
FEBRUARY = absent(date(2026, 2, 11), date(2026, 2, 11), 8)
JULY = absent(date(2026, 7, 8), date(2026, 7, 8), 8)
#: Fifteen days at the end of April and sixteen at the start of May.
LATE_APRIL = absent(date(2026, 4, 16), date(2026, 4, 30), 88)
EARLY_MAY = absent(date(2026, 5, 1), date(2026, 5, 16), 80)


def extra_months(ccnl_id: str, level: str, *leaves: AbsenceEvent) -> tuple[str, str]:
    """Return the quattordicesima and the tredicesima of 2026.

    Returns:
        The two amounts; the run of neither may ask for ``suspends_accrual``.
    """
    year = _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                roles=frozenset(),
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            default_facts=PeriodFacts(),
            periods={
                f"2026-{leave.event_date.month:02d}-regular": PeriodFacts(
                    events=(leave,)
                )
                for leave in leaves
            },
        )
    )
    paid = {
        kind: str(item.amount)
        for run in year.period_results
        for item in run.pay_items
        for kind in ("fourteenth", "thirteenth")
        if item.item_id.startswith("base_salary") and item.item_id.endswith(kind)
    }
    return paid["fourteenth"], paid["thirteenth"]


def last_ratei(ccnl_id: str, *leaves: AbsenceEvent) -> dict[str, Decimal]:
    """Run January to May of a level 4, each month on the state of the one before.

    Returns:
        The extra months the payslip of May pays to who leaves on the 31st.
    """
    hired = date(2026, 1, 1)
    state, paid = fresh_tax_year(2026), {}
    for month in range(1, 6):
        ended = date(2026, 5, 31) if month == 5 else None
        cause = TerminationCause.MUTUAL_AGREEMENT if ended else None
        result = _ENGINE.calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, month),
                payment_date=date(2026, month, 28),
                employment=Employment(
                    ccnl_id=ccnl_id,
                    level_code="4",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired, ended, cause),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    roles=frozenset(),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(
                    events=tuple(x for x in leaves if x.event_date.month == month)
                ),
                opening_state=state,
            )
        )
        state = result.closing_state
        paid = {
            name: sum(
                (i.amount for i in result.pay_items if name in i.item_id), Decimal(0)
            )
            for name in ("thirteenth", "fourteenth")
        }
    return paid
