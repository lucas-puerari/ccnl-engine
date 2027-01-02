"""Full payroll runs for the cases of the railway agreement (Mobilità, Area AF).

Text of 22 May 2025, PDF pages.  From June 2026 the minimum of C2 is 2,074.62 and
of B1 2,286.99 (art. 68, p. 117); the lowest professional pay is 64.00 in group C
and 104.02 in group B (art. 72, pp. 121-122).
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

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
    EmploymentPeriod,
    NoPensionFund,
    PeriodState,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from decimal import Decimal

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

AGENS = "trasporto-ferroviario-agens"


def run(
    level: str = "C2",
    month: int = 9,
    *,
    year: int = 2026,
    kind: str = "regular",
    roles: Iterable[str] | None = (),
    events: tuple[WorkEvent, ...] = (),
    hired: date = date(2026, 1, 1),
    ended: date | None = None,
    worker: dict[str, Any] | None = None,
    facts: dict[str, Any] | None = None,
    opening: PeriodState | None = None,
) -> PeriodResult:
    """Run one payslip of a permanent, full-time worker.

    ``roles`` holds the professional figure; ``None`` leaves it unstated.
    ``worker`` and ``facts`` add to the employment and to the month; ``opening`` is
    the state the earlier months leave.

    Returns:
        The result of the run.
    """
    employment: dict[str, Any] = {
        "ccnl_id": AGENS,
        "level_code": level,
        "contract_type": Permanent(),
        "employment_period": EmploymentPeriod(
            hired,
            ended,
            TerminationCause.DISMISSAL if ended else None,
            just_cause=False if ended else None,
        ),
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        "pension_fund": NoPensionFund(),
        "tfr_treasury_fund": False,
        "roles": None if roles is None else frozenset(roles),
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=getattr(PayrollRun, kind)(year, month),
            payment_date=date(year, 7 if kind == "fourteenth" else month, 27),
            employment=Employment(**{**employment, **(worker or {})}),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=events, **(facts or {})),
            opening_state=opening or PeriodState.zero(),
        )
    )


def added(
    level: str = "C2",
    month: int = 9,
    *,
    roles: Iterable[str] | None = (),
    events: tuple[WorkEvent, ...] = (),
    hired: date = date(2026, 1, 1),
    worker: dict[str, Any] | None = None,
    facts: dict[str, Any] | None = None,
) -> Decimal:
    """Return what the events and the facts of the month add to the gross.

    Returns:
        The gross of the run less the one of the same run without them.
    """
    plain = run(level, month, roles=roles, hired=hired, worker=worker)
    full = run(
        level,
        month,
        roles=roles,
        hired=hired,
        worker=worker,
        events=events,
        facts=facts,
    )
    return full.period_gross - plain.period_gross


def notices(result: PeriodResult) -> set[str]:
    """Return the codes of the notices that do not block the run.

    Returns:
        The codes.
    """
    return {issue.code for issue in result.issues if not issue.blocks}
