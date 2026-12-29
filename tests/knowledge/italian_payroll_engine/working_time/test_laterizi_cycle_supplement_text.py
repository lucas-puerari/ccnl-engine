"""Laterizi art. 68 (CCNL of 12 February 2020, PDF p. 71): the 5% of the cycle.

"Ai lavoratori che svolgono mansioni collegate col ciclo produttivo, per le
ore prestate oltre le 40 e fino alle 50 settimanali, sarà corrisposta, in
aggiunta alle relative quote orarie di cui sopra, una maggiorazione pari al
5% del minimo tabellare e della indennità di contingenza".

Level D, March 2026: minimo 1,379.12 and contingenza 515.99, 1,895.11.  At
50 hours the ten hours past 40 add 5% x 1,895.11 x 10/40 = 23.69; at 45
hours 5% x 1,895.11 x 5/40 = 11.84.  A discontinuous worker without the
role is paid none.  The hourly quota of ten hours stays 108.91: the
maggiorazione is not in the hourly base.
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
_CYCLE = frozenset({"ciclo_produttivo"})


def _run(week: int, roles: frozenset[str], *events: OvertimeEvent) -> PeriodResult:
    employment = Employment(
        ccnl_id="laterizi-industria-f021",
        level_code="D",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED, None),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
        full_time_weekly_hours=WeeklyHours(Decimal(week)),
        roles=roles,
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 18),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _supplement(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_LONG_WEEK_RATE")
    ]


@pytest.mark.parametrize(
    ("week", "roles", "paid"),
    [
        (50, _CYCLE, [Decimal("23.69")]),
        (45, _CYCLE, [Decimal("11.84")]),
        (50, frozenset(), []),
    ],
    ids=["cycle-50", "cycle-45", "not-cycle"],
)
def test_the_five_percent_of_the_hours_past_forty(
    week: int, roles: frozenset[str], paid: list[Decimal]
) -> None:
    """5% of minimo and contingenza for each hour past 40, to the cycle only."""
    assert _supplement(_run(week, roles)) == paid


def test_the_hourly_quota_leaves_it_out() -> None:
    """Ten hours at the plain quota: 108.91, as without the maggiorazione."""
    hours = OvertimeEvent(date(2026, 3, 10), Decimal(10), multiplier=Decimal(1))
    result = _run(50, _CYCLE, hours)

    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal("108.91")]
