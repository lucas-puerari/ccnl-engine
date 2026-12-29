"""The day a CCNL adds to the paternity leave: its lines, kinds and days.

Tessile PMI Uniontessile art. 58: one day more "a carico azienda".  Operaio
level 1, December base 1,800.00, eleven working days from Monday 12 January
2026: the ten statutory days withheld and advanced by INPS, the eleventh
withheld and paid back by the employer.
"""

from __future__ import annotations

from datetime import date, timedelta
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
from italian_payroll_engine.events import InpsSicknessBase, PaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)


def _working_days(start: date, count: int) -> tuple[date, ...]:
    days: list[date] = []
    day = start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return tuple(days)


def _result(days: tuple[date, ...]) -> PeriodResult:
    leave = PaternityLeaveEvent(days, InpsSicknessBase(Decimal(1800), Decimal(0)))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 31),
            employment=Employment(
                ccnl_id="tessile-pmi-uniontessile",
                level_code="1",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(30)),
            facts=PeriodFacts(events=(leave,)),
        )
    )


def test_each_line_carries_its_kind_and_days() -> None:
    """Ten INPS days withheld and advanced; the eleventh withheld and paid."""
    result = _result(_working_days(date(2026, 1, 12), 11))
    lines = {
        item.item_id.rsplit("_", 1)[1]: (
            item.kind,
            item.quantity,
            getattr(item, "absence_days", None),
        )
        for item in result.pay_items
        if "_evt0_" in item.item_id
    }

    assert lines == {
        "abs": ("absence_deduction", Decimal(10), Decimal(10)),
        "inps": ("maternity_item", Decimal(1), Decimal(10)),
        "ownabs": ("absence_deduction", Decimal(1), Decimal(1)),
        "own": ("absence_integration_item", Decimal(1), Decimal(1)),
    }
