"""Overtime of the discontinuous workers of Commercio, against the 2026 text.

- Art. 150 (PDF p. 180): the normal week of custodi, guardiani, portieri,
  uscieri and the other discontinuous or waiting staff "è fissata nella
  misura di 45 ore settimanali". The employment states it as
  ``full_time_weekly_hours`` 45.
- Art. 211 lett. c) (PDF p. 197): the hourly quota divisor is "195, per il
  personale la cui durata normale di lavoro è di 45 ore settimanali".
- Art. 152 (PDF p. 181): overtime is paid with the hourly quota and "15%
  (quindici per cento) per le prestazioni di lavoro dalla 41a alla 48a ora
  settimanale; 20% (venti per cento) per le prestazioni di lavoro eccedenti
  la 48a ora settimanale".

Level 4 in March 2026: paga base 1257.46 plus contingenza and EDR 524.22 is
1781.68 a month, 1781.68 / 195 = 9.1368 an hour. Two overtime hours past
the 45th: 2 x 9.1368 x 1.15 = 21.01. The 48th and 49th hour:
9.1368 x (1.15 + 1.20) = 21.47.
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
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2025, 1, 1)
_WEEK = WeeklyHours(Decimal(45))


def _overtime(hours_before: Decimal | None) -> tuple[Decimal | str, Decimal]:
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=hours_before,
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=_WEEK,
                full_time_weekly_hours=_WEEK,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    divisor = next(
        d.inputs["hourly_divisor"]
        for d in result.decisions
        if d.capability == "overtime" and "hourly_divisor" in d.inputs
    )
    (earning,) = [i for i in result.pay_items if type(i).__name__ == "OvertimeEarning"]
    return divisor, earning.amount


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hours_before", "amount"),
    [(None, Decimal("21.01")), (Decimal(47), Decimal("21.47"))],
    ids=["past-the-45th-hour", "past-the-48th-hour"],
)
def test_the_overtime_of_a_45_hour_week(
    hours_before: Decimal | None, amount: Decimal
) -> None:
    """The quota of 195 hours, with 15% to the 48th hour and 20% after."""
    assert _overtime(hours_before) == (Decimal(195), amount)
