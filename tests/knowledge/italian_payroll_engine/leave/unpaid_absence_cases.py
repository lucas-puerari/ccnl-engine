"""Runs of 2026 with an absence without pay, for the clauses on the paid permits.

April 2026 begins on a Wednesday: 26 days from Monday to Saturday, 21 working
days from Monday to Friday once Easter Monday, the 6th, is left out (25 April
is a Saturday).
"""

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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    AbsenceEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

_PLACES = Decimal("0.0001")

#: A month of parental leave, April 2026.
PARENTAL = ParentalLeaveEvent(
    date(2026, 4, 1), date(2026, 4, 30), date(2025, 6, 1), ParentalLeaveTaken(0, 0, 0)
)


def absent(first: int, last: int, hours: int, month: int = 4) -> AbsenceEvent:
    """Return an absence without pay of 2026 that leaves the other institutes.

    Returns:
        The absence, ``suspends_accrual`` false as in a strike.
    """
    return AbsenceEvent(
        date(2026, month, first),
        Decimal(hours),
        end_date=date(2026, month, last),
        hourly_rate=Decimal(5),
        suspends_accrual=False,
    )


#: A month of unpaid leave; its first half; Monday to Friday; a strike; an hour.
MONTH, HALF, WEEK, STRIKE, HOUR = (
    absent(1, 30, 168),
    absent(1, 15, 80),
    absent(13, 17, 40),
    absent(8, 8, 8),
    absent(8, 8, 1),
)


def month(
    ccnl_id: str,
    level: str,
    *events: WorkEvent,
    of: int = 4,
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    opening: PeriodState | None = None,
) -> PeriodResult:
    """Return the regular run of a month of 2026, a firm of 20 employees.

    Returns:
        The result; one ``ended`` pays the permits left.
    """
    cause = TerminationCause.RESIGNATION if ended else None
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, of),
            payment_date=date(2026, of, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended, ended_by=cause),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
            opening_state=opening or PeriodState.zero(),
        )
    )


def accrued(result: PeriodResult) -> dict[str, Decimal]:
    """Return the leave accrued by bucket.

    Returns:
        Hours or days, to four decimals.
    """
    return {
        b.bucket.value: Decimal(b.accrued).quantize(_PLACES)
        for b in result.leave_balances
    }


def paid(result: PeriodResult) -> dict[str, Decimal]:
    """Return the leave paid at the end of the employment by bucket.

    Returns:
        The amounts.
    """
    return {
        i.item_id.removeprefix("leave_").split("_2026")[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }
