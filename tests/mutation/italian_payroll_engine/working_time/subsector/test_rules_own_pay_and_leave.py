"""The allowances, the yearly bonus and the leave a sub-sector sets for itself."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.holiday_bonus.models import HolidayBonus
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.leave.models import LeaveRules, WeekDaysLeave
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.models import SubsectorRules
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from italian_payroll_engine.working_time.tfr.models import (
    SupplementTfr,
    SupplementTfrRule,
)

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)
_CCNL = load_ccnl("ceramica-industria-confindustria")
_FIRST, _SECOND = _CCNL.levels[0].code, _CCNL.levels[1].code
_OPERAIO = WorkerCategory.OPERAIO


def _allowance(code: str, value: str) -> Allowance:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(value)
    )
    return Allowance(code=code, description=code, monthly=TimeSeries(periods=(period,)))


def _days(days: int) -> LeaveRules:
    return LeaveRules(default_annual_days=Decimal(days))


_BONUS = HolidayBonus(rate=Decimal("0.22"), payment_month=7, provenance=_CLAUSE)
_OWN = _allowance("OWN", "33")
_OUT = SupplementTfrRule(
    overtime=SupplementTfr.EXCLUDED,
    premiums=SupplementTfr.EXCLUDED,
    individual=SupplementTfr.EXCLUDED,
    provenance=_CLAUSE,
)
_WORK = CCNLWorkRules(
    leave_rules=_days(20),
    leave_rules_by_level={_FIRST: _days(21)},
    leave_rules_by_category={_OPERAIO: _days(22)},
    subsector_rules={
        "own": SubsectorRules(
            allowances_by_level={_FIRST: (_OWN,), _SECOND: ()},
            holiday_bonus=_BONUS,
            leave_rules=_days(27),
        ),
        "kinds": SubsectorRules(
            leave_rules=_days(24),
            leave_rules_by_category={_OPERAIO: _days(23)},
            supplement_tfr=_OUT,
        ),
        "plain": SubsectorRules(),
    },
)
_BASE = _CCNL.model_copy(update={"work_rules": _WORK})


def test_a_level_pays_the_allowances_of_the_sub_sector_alone() -> None:
    """A level listed has those of the list, none for an empty one."""
    ccnl, _ = with_subsector(_BASE, "own", _OPERAIO)

    assert ccnl.levels[0].fixed_allowances == (_OWN,)
    assert ccnl.levels[1].fixed_allowances == ()
    assert ccnl.levels[2:] == _BASE.levels[2:]


def test_the_bonus_of_the_sub_sector_replaces_the_one_of_the_ccnl() -> None:
    """A sub-sector without its own keeps the clause of the CCNL."""
    own, _ = with_subsector(_BASE, "own", _OPERAIO)
    plain, _ = with_subsector(_BASE, "plain", _OPERAIO)

    assert own.parameters.holiday_bonus == _BONUS
    assert plain.parameters.holiday_bonus == _CCNL.parameters.holiday_bonus
    assert plain.levels == _BASE.levels


@pytest.mark.parametrize(
    ("subsector", "level", "days"),
    [
        pytest.param("own", _FIRST, 27, id="own-for-the-level"),
        pytest.param("own", _SECOND, 27, id="own-for-the-category"),
        pytest.param("plain", _FIRST, 21, id="level-of-the-ccnl"),
        pytest.param("plain", _SECOND, 22, id="category-of-the-ccnl"),
    ],
)
def test_the_leave_of_the_sub_sector_is_the_one_of_every_worker(
    subsector: str, level: str, days: int
) -> None:
    """No rule by level or by category of the CCNL takes its place again."""
    ccnl, _ = with_subsector(_BASE, subsector, _OPERAIO)
    work = with_sickness_variant(ccnl, _OPERAIO, None, level).work_rules

    assert work is not None
    assert work.leave_rules == _days(days)


@pytest.mark.parametrize(
    ("category", "days"), [(_OPERAIO, 23), (WorkerCategory.IMPIEGATO, 24), (None, 24)]
)
def test_a_category_of_the_sub_sector_has_its_own_leave(
    category: WorkerCategory | None, days: int
) -> None:
    """The others take the one of the sub-sector, none that of the CCNL."""
    ccnl, _ = with_subsector(_BASE, "kinds", category)
    work = with_sickness_variant(ccnl, category, None, _FIRST).work_rules

    assert work is not None
    assert work.leave_rules == _days(days)


@pytest.mark.parametrize(
    ("subsector", "rule"), [("kinds", _OUT), ("plain", _WORK.supplement_tfr)]
)
def test_the_tfr_rule_of_the_sub_sector(
    subsector: str, rule: SupplementTfrRule | None
) -> None:
    """In place of the CCNL's, which stays where there is none."""
    work = with_subsector(_BASE, subsector, _OPERAIO)[0].work_rules

    assert work is not None
    assert work.supplement_tfr == rule


@pytest.mark.parametrize("by_category", [False, True])
def test_leave_that_varies_with_the_week_is_refused(*, by_category: bool) -> None:
    """The week is read before the sub-sector: its days would be ignored."""
    week = WeekDaysLeave(days=6, annual_days=Decimal(26), provenance=_CLAUSE)
    leave = LeaveRules(default_annual_days=Decimal(22), week_days_annual_days=(week,))

    with pytest.raises(ValidationError, match="working week"):
        SubsectorRules(
            leave_rules=_days(20) if by_category else leave,
            leave_rules_by_category={_OPERAIO: leave} if by_category else {},
        )


def test_leave_by_category_alone_is_refused() -> None:
    """The other categories would have none of the sub-sector."""
    with pytest.raises(ValidationError, match="need those of the others"):
        SubsectorRules(leave_rules_by_category={_OPERAIO: _days(23)})
