"""Edilizia ANCE Art. 78: the supplementary hours of a part-time operaio.

Level 1, January 2026, 20 of 40 weekly hours, 86.5 hours worked: the hourly
elements of the percentages are 6.17 + 2.96 = 9.13.  Ten
supplementary hours paid at the hour and its 20% count 12 hours in the
bases of the riposi annui and of the Cassa Edile accrual: 98.5 hours, base
899.31, riposi 4.95% 44.52, Cassa Edile 18.5% 166.37.  The TFR takes their
compensation, 12 hours at 1,580.23 / 173 = 109.61, over 13.5: 8.12 more quota.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_OPERAIO = Employment(
    ccnl_id="edilizia-ance",
    level_code="1",
    category=WorkerCategory.OPERAIO,
    seniority=new_hire(),
    pension_fund=NoPensionFund(),
    contract_type=Permanent(),
    weekly_hours=WeeklyHours(Decimal(20)),
    full_time_weekly_hours=WeeklyHours(Decimal(40)),
)


def _run(kind: OvertimeKind | None) -> PeriodResult:
    events = (
        ()
        if kind is None
        else (OvertimeEvent(date(2026, 1, 15), Decimal(10), kind=kind),)
    )
    return regular_period(
        employment=_OPERAIO,
        events=events,
        current_year=employment_only(),
        ordinary_hours_worked=ContributableHours(Decimal("86.5")),
    )


def _item(result: PeriodResult, prefix: str) -> Decimal:
    (item,) = [i for i in result.pay_items if i.item_id.startswith(prefix)]
    return item.amount


def _extra_quota(result: PeriodResult) -> Decimal:
    (tfr,) = [d for d in result.decisions if d.capability == "tfr"]
    base = (Decimal(str(tfr.inputs["base"])) / Decimal("13.5")).quantize(
        Decimal("0.01")
    )
    return Decimal(str(tfr.inputs["quota"])) - base


@pytest.mark.parametrize(
    ("kind", "riposi", "cassa"),
    [
        (None, "39.09", "146.10"),
        (OvertimeKind.SUPPLEMENTARY, "44.52", "166.37"),
        (OvertimeKind.WEEKDAY, "39.09", "146.10"),
    ],
    ids=["none", "supplementary", "overtime"],
)
def test_supplementary_hours_join_the_percentages(
    kind: OvertimeKind | None, riposi: str, cassa: str
) -> None:
    """Only the supplementary hours count, at 1.20 each."""
    result = _run(kind)

    assert _item(result, "riposi_annui_") == Decimal(riposi)
    assert _item(result, "cassa_edile_2") == Decimal(cassa)


def test_supplementary_compensation_enters_the_tfr() -> None:
    """The quota adds the compensation over 13.5, not an overtime's."""
    assert _extra_quota(_run(None)) == 0
    assert _extra_quota(_run(OvertimeKind.WEEKDAY)) == 0
    assert _extra_quota(_run(OvertimeKind.SUPPLEMENTARY)) == Decimal("8.12")
