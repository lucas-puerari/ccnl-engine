"""Full payroll runs for the Telecomunicazioni (Asstel) text cases.

Level C1 from January to November 2026 (Allegato 1, tabella b, PDF p. 154):
1,948.73 of minimo, ex contingenza and EDR and 40.00 of sector element,
1,988.73 a month: 11.4956 an hour over 173 and 76.49 a day over 26 (art. 40).
The premiums of art. 30 are on 1,948.73 over 173, 11.2644 an hour.
"""

from __future__ import annotations

import re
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
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PeriodState,
    Permanent,
    PriorYearTaxFacts,
    RunKind,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

CCNL = "telecomunicazioni-asstel"


def run_tlc(
    month: int = 3,
    *,
    kind: RunKind = RunKind.REGULAR,
    level: str = "C1",
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    period: EmploymentPeriod | None = None,
    events: tuple[WorkEvent, ...] = (),
    employment: dict[str, Any] | None = None,
    employer: dict[str, Any] | None = None,
    opening: PeriodState | None = None,
    year: int = 2026,
    prior_year: PriorYearTaxFacts | None = None,
) -> PeriodResult:
    """Calculate a run of a full-time impiegato, a quadro at level D1.

    Returns:
        The payroll result for the specified month and events.
    """
    worker: dict[str, Any] = {
        "ccnl_id": CCNL,
        "level_code": level,
        "category": WorkerCategory.QUADRO
        if level.endswith("D1")
        else WorkerCategory.IMPIEGATO,
        "contract_type": Permanent(),
        "employment_period": period
        or EmploymentPeriod(
            hired,
            ended,
            TerminationCause.DISMISSAL if ended else None,
            just_cause=False if ended else None,
        ),
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        "pension_fund": NoPensionFund(),
        "tfr_treasury_fund": False,
        **(employment or {}),
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun(run_kind=kind, month=month, year=year),
            payment_date=date(year, month, 27),
            employment=Employment(**worker),
            employer=EmployerProfile(**{
                "headcount": Headcount(20),
                **(employer or {}),
            }),
            facts=PeriodFacts(events=events),
            opening_state=opening or PeriodState.zero(),
            prior_year=prior_year or PriorYearTaxFacts(),
        )
    )


def events_pay(result: PeriodResult) -> list[str]:
    """Return the amounts of the pay items of the events, in order.

    Returns:
        One amount for each item posted by an event.
    """
    return [str(i.amount) for i in result.pay_items if "_evt" in i.item_id]


def cents(result: PeriodResult, *items: str) -> dict[str, str]:
    """Return the amounts of the pay items named, ``"0.00"`` for one not there.

    Returns:
        The amounts by the name asked for, without the period of the item id.
    """
    found = {
        re.split(r"_20\d\d-", i.item_id)[0]: str(i.amount)
        for i in result.pay_items
        if "_evt" not in i.item_id
    }
    return {name: found.get(name, "0.00") for name in items}
