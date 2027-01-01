"""The 25-day quota: Attività minerarie and the Vetro lampade e display.

Attività minerarie (CNEL 605), operai art. 10 c. 2 and impiegati art. 6 c.
2: "La retribuzione giornaliera si ottiene dividendo la retribuzione
mensile per 25"; operai art. 9 c. 5: the days present are paid "quando
queste non raggiungono metà mese", the days absent are deducted "in tutti
gli altri casi".  Vetro art. 28, lampade e display: "Per i lavoratori di
cui al gruppo 1) e 2) [...] si divide lo stipendio stesso per 25".

June 2026 has 26 Mondays to Saturdays.  LD_C (1.939,82) hired on 15 June:
14 days, 1939.82 x 14 / 25 = 1086.30.  Minerarie level 5 (2.183,19) hired
on 10 June, 18 days: the impiegato 18 / 25 = 1571.90, the operaio past half
the month 25 - 8 = 17 / 25 = 1484.57; hired on 22 June, 8 days, both 8 / 25
= 698.62.  One day of parental leave deducts a 25th: 77.59 (LD_C), 69.58
(LD_D, impiegato in the bundle), 87.33 (Minerarie); the LD_L operaio a 26th,
1125.88 / 26 = 43.30.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.events import ParentalLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

_VETRO = "vetro-meccanizzato-assovetro"
_MINERARIE = "attivita-minerarie-assorisorse"
_LEAVE = ParentalLeaveEvent(
    date(2026, 6, 9),
    date(2026, 6, 9),
    date(2022, 1, 1),
    ParentalLeaveTaken(0, 0, 0),
    parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
    topped_up_days_before=0,
)


def _run(
    ccnl: str,
    level: str,
    *,
    started_on: date | None = None,
    category: WorkerCategory | None = None,
    leave: bool = False,
) -> dict[str, Decimal]:
    subsector = "lampade_display" if ccnl == _VETRO else None
    result = regular_period(
        employment=Employment(
            ccnl_id=ccnl,
            level_code=level,
            seniority=new_hire(),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
            employment_period=None
            if started_on is None
            else EmploymentPeriod(started_on),
            category=category,
        ),
        month=6,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        current_year=employment_only(),
        events=(_LEAVE,) if leave else (),
    )
    assert "partial_month_rule_missing" not in {i.code for i in result.issues}
    return {i.kind: i.amount for i in result.pay_items}


@pytest.mark.parametrize(
    ("ccnl", "level", "category", "started_on", "base"),
    [
        (_VETRO, "LD_C", None, date(2026, 6, 15), "1086.30"),
        (_MINERARIE, "5", WorkerCategory.IMPIEGATO, date(2026, 6, 10), "1571.90"),
        (_MINERARIE, "5", WorkerCategory.OPERAIO, date(2026, 6, 10), "1484.57"),
        (_MINERARIE, "5", WorkerCategory.IMPIEGATO, date(2026, 6, 22), "698.62"),
        (_MINERARIE, "5", WorkerCategory.OPERAIO, date(2026, 6, 22), "698.62"),
    ],
)
def test_a_hire_mid_month_is_paid_in_25ths(
    ccnl: str,
    level: str,
    category: WorkerCategory | None,
    started_on: date,
    base: str,
) -> None:
    """The days covered at a 25th; the operai deduct the absences past half."""
    items = _run(ccnl, level, started_on=started_on, category=category)
    assert items["base_salary_earning"] == Decimal(base)


@pytest.mark.parametrize(
    ("ccnl", "level", "category", "deduction"),
    [
        (_VETRO, "LD_C", None, "77.59"),
        (_VETRO, "LD_D", None, "69.58"),
        (_VETRO, "LD_L", None, "43.30"),
        (_MINERARIE, "5", WorkerCategory.OPERAIO, "87.33"),
    ],
)
def test_a_day_of_insured_absence_takes_the_daily_quota(
    ccnl: str, level: str, category: WorkerCategory | None, deduction: str
) -> None:
    """A day of parental leave deducts the daily quota of the worker."""
    items = _run(ccnl, level, category=category, leave=True)
    assert items["absence_deduction"] == Decimal(deduction)
