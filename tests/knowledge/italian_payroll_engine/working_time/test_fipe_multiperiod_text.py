"""FIPE art. 117, the multi-period schedule (CCNL of 8 February 2018).

Signed scan, sha256 32a2831b6ff1..., PDF pp. 96-97: the employer may run
weeks "sino al limite di 48 ore settimanali, per un massimo di 20
settimane" (c. 4), offset by "una pari riduzione dell'orario di lavoro"
(c. 5); "I lavoratori interessati percepiranno la retribuzione relativa
all'orario settimanale contrattuale, sia nei periodi di superamento che in
quelli di corrispondente riduzione" (c. 7); the overtime "decorre dalla
prima ora successiva all'orario definito per il medesimo periodo" (c. 8).

Level 4, March 2026, 1,652.69 a month, 1,652.69 / 172 = 9.6087 an hour
(art. 160):

- the eight hours of a 48-hour programme week, on weekdays or a Saturday,
  add nothing: the month pays 1,652.69;
- two hours past the programme are overtime at 30% (art. 126):
  2 x 9.6087 x 1.30 = 24.98.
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
)
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)


def _pay(*events: OvertimeEvent) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )
    return {
        i.item_id.removesuffix("_2026-03-regular").removeprefix("2026-03-regular_"): (
            i.amount
        )
        for i in result.pay_items
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    "kind",
    [OvertimeKind.MULTIWEEK, OvertimeKind.MULTIWEEK_SATURDAY],
    ids=["weekday", "saturday"],
)
def test_the_programme_hours_are_paid_by_the_contractual_week(
    kind: OvertimeKind,
) -> None:
    """Eight hours above the 40-hour week in the programme: no premium.

    Every item of the month (pay, contributions, IRPEF, TFR) is the one of
    the month without the hours, which post 0.00.
    """
    pay = _pay(OvertimeEvent(date(2026, 3, 10), Decimal(8), None, kind=kind))

    assert pay["base_salary"] == Decimal("1652.69")
    assert pay == _pay() | {"evt0": Decimal("0.00")}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_hours_past_the_programme_are_overtime() -> None:
    """Two hours past the 48-hour programme week at 30%: 24.98."""
    pay = _pay(OvertimeEvent(date(2026, 3, 10), Decimal(2), None))

    assert pay["base_salary"] == Decimal("1652.69")
    assert pay["evt0"] == Decimal("24.98")
