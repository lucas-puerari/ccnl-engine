"""The clauses of a CCNL on the pay of a part time (Chimica art. 3 D 17 and 20)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.part_time.rules import with_part_time_pay
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_CCNL = load_ccnl("chimica-farmaceutica-federchimica")
_WORK = present(_CCNL.work_rules)
_PAY = present(_WORK.part_time_pay)
_DAY = date(2026, 9, 1)
_WEEKEND = "part_time_fine_settimana"


def _request(
    weekly: int | None = 20, *roles: str, hired: date | None = None
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            weekly_hours=None if weekly is None else WeeklyHours(Decimal(weekly)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            held_roles=frozenset(roles),
            employment_period=None if hired is None else EmploymentPeriod(hired, None),
            employer=SimpleNamespace(
                headcount=SimpleNamespace(value=50), subsector=None
            ),
        ),
    )


def _with(**changes: object) -> CCNL:
    return _CCNL.model_copy(update={"work_rules": _WORK.model_copy(update=changes)})


def _added(ccnl: CCNL) -> list[Allowance]:
    before = {a.code for a in _CCNL.level_by_code("D1").fixed_allowances}
    codes = {tuple(a.code for a in lv.fixed_allowances[-2:]) for lv in ccnl.levels}
    assert codes
    added = ccnl.level_by_code("D1").fixed_allowances
    return [a for a in added if a.code not in before]


@pytest.mark.parametrize("weekly", [None, 40])
def test_a_full_time_has_the_ccnl_as_it_is(weekly: int | None) -> None:
    """No weekly hours, or those of the full time."""
    assert with_part_time_pay(_CCNL, _request(weekly, _WEEKEND), _DAY) is _CCNL


def test_a_ccnl_without_the_clauses_is_as_it_is() -> None:
    """No work rules, no clause, or an empty one."""
    bare = _CCNL.model_copy(update={"work_rules": None})
    none = _with(part_time_pay=None)
    empty = _with(part_time_pay=_PAY.model_copy(update={"permit_indemnity": None}))
    for ccnl in (bare, none, empty):
        assert with_part_time_pay(ccnl, _request(), _DAY) is ccnl


def test_the_permits_are_paid_and_do_not_accrue() -> None:
    """68 hours over 175 x 12, on every level; the ex festività stay."""
    ccnl = with_part_time_pay(_CCNL, _request(hired=date(2020, 1, 1)), _DAY)
    (line,) = _added(ccnl)

    assert line.code == "INDENNITA_PART_TIME_ROL"
    assert line.percentage_rate == Decimal(68) / (175 * 12)
    assert (line.months_per_year, line.tfr_relevant) == (12, False)
    assert (line.absence_relevant, line.indemnity_relevant) == (False, False)
    assert line.percentage_include_seniority
    assert line.monthly.value_at(date.min) == 0
    assert line.provenance is present(_PAY.permit_indemnity).provenance
    assert line.description == present(_PAY.permit_indemnity).description
    assert all(lv.fixed_allowances[-1] is line for lv in ccnl.levels)
    leave = present(present(ccnl.work_rules).leave_rules)
    assert [p.bucket for p in leave.permits] == [LeaveBucket.EX_FESTIVITA]


@pytest.mark.parametrize("role", ["rol_in_riposi", "turno_3x7", "turno_2x7"])
def test_who_takes_the_hours_or_has_none(role: str) -> None:
    """The hours accrue as those of the full time, in proportion."""
    assert with_part_time_pay(_CCNL, _request(20, role), _DAY) is _CCNL


def test_a_ccnl_without_leave_rules_pays_no_permits() -> None:
    """Nothing to stand for."""
    ccnl = _with(leave_rules=None)
    assert with_part_time_pay(ccnl, _request(), _DAY) is ccnl


@pytest.mark.parametrize(
    ("weekly", "rate"),
    [(16, "0.35"), (20, "0.35"), (24, "0.40"), (30, "0.45")],
)
def test_the_weekend_premium(weekly: int, rate: str) -> None:
    """35%, and 30% of the hours past 20 over those of the week."""
    ccnl = with_part_time_pay(_CCNL, _request(weekly, _WEEKEND), _DAY)
    line = _added(ccnl)[-1]
    clause = present(_PAY.weekend)

    assert line.code == "MAGGIORAZIONE_FINE_SETTIMANA"
    assert line.percentage_rate == Decimal(rate)
    assert line.percentage_base_allowances == clause.base_allowances
    assert line.months_per_year is None
    assert line.absence_relevant
    assert not line.tfr_relevant


def test_the_bands_of_the_weekend_replace_those_of_their_work() -> None:
    """The day shift, the elastic hours and the fixed amount of a night stay."""
    ccnl = with_part_time_pay(_CCNL, _request(16, _WEEKEND), _DAY)
    supplements = present(present(ccnl.work_rules).time_supplements)
    clause = present(_PAY.weekend)
    works = {b.work for b in clause.supplement_bands}
    general = [b for b in supplements.supplement_bands if b.work in works and b.added]

    assert [b.code for b in general] == ["CHIM_TURNO_NOTTURNO_CIFRA"]
    codes = [b.code for b in supplements.supplement_bands]
    assert "CHIM_TURNO_DIURNO" in codes
    assert "CHIM_FESTIVO" not in codes
    assert supplements.supplement_bands[-9:] == clause.supplement_bands
    overtime = [b.code for b in supplements.overtime_bands]
    assert overtime[-8:] == [b.code for b in clause.overtime_bands]
    assert not {"OT_DIURNO", "OT_FESTIVO", "OT_NOTTURNO_FESTIVO"} & set(overtime)
    assert "OT_SUPPLEMENTARE" in overtime
