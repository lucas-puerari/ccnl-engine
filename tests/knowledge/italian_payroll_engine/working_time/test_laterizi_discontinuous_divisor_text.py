"""Laterizi arts. 23 and 68 (CCNL of 12 February 2020): the discontinuous workers.

Art. 68 (PDF p. 70): "la retribuzione mensile sarà pari a quella del
lavoratore continuo della corrispondente qualifica (40 ore).  A tale importo
verranno aggiunte tante quote orarie quante sono le ore retribuibili oltre le
40 e fino all'orario settimanale assegnato".  Art. 23 (PDF p. 40): the hourly
quota is the monthly pay over 174, "per gli addetti ai lavori discontinui con
50 ore settimanali [...] per 217,5", proportionally less below 50 hours.

Level D, March 2026: minimo 1,379.12 and contingenza 515.99 (the hourly base;
the EDR is left out).  At 50 hours they are paid times 50/40 (1,723.90 and
644.99), at 45 hours times 45/40 (1,551.51 and 580.49); over 217.5 and 195.75
the hourly quota is the same 10.8914 as over 174: ten hours are 108.91.  The
13th of December 2026 follows the pay of the worker's own week ("sarà tenuto
conto della normale retribuzione percepita dal discontinuo in relazione al
proprio orario").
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
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.inputs import OvertimeEvent

pytestmark = pytest.mark.census("laterizi-industria-f021")

_HIRED = date(2025, 1, 1)
_WEEKS = [None, 50, 45]
_IDS = ["ordinary", "discontinuous-50", "discontinuous-45"]


def _run(week: int | None, run: PayrollRun, *events: OvertimeEvent) -> PeriodResult:
    employment = Employment(
        ccnl_id="laterizi-industria-f021",
        level_code="D",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        full_time_weekly_hours=None if week is None else WeeklyHours(Decimal(week)),
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 18),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _items(result: PeriodResult, *prefixes: str) -> list[Decimal]:
    return [
        next(i.amount for i in result.pay_items if i.item_id.startswith(prefix))
        for prefix in prefixes
    ]


@pytest.mark.parametrize("week", _WEEKS, ids=_IDS)
def test_the_hourly_quota_is_the_same_for_every_week(week: int | None) -> None:
    """Ten hours at the plain hourly quota: 108.91 whatever the week."""
    hours = OvertimeEvent(date(2026, 3, 10), Decimal(10), multiplier=Decimal(1))
    result = _run(week, PayrollRun.regular(2026, 3), hours)
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal("108.91")]


@pytest.mark.parametrize(
    ("week", "minimo", "contingenza"),
    [(None, "1379.12", "515.99"), (50, "1723.90", "644.99"), (45, "1551.51", "580.49")],
    ids=_IDS,
)
def test_the_hours_beyond_forty_are_paid(
    week: int | None, minimo: str, contingenza: str
) -> None:
    """Art. 68: minimo and contingenza times hours/40, the EDR unchanged."""
    result = _run(week, PayrollRun.regular(2026, 3))
    assert _items(result, "base_salary", "allowance_CONTINGENZA", "allowance_EDR") == [
        Decimal(minimo),
        Decimal(contingenza),
        Decimal("10.33"),
    ]


def test_the_thirteenth_follows_the_week() -> None:
    """December 2026 at 50 hours: 1,430.08 x 1.25 = 1,787.60 and 644.99."""
    result = _run(50, PayrollRun.thirteenth(2026, 12))
    assert _items(result, "base_salary", "allowance_CONTINGENZA") == [
        Decimal("1787.60"),
        Decimal("644.99"),
    ]
