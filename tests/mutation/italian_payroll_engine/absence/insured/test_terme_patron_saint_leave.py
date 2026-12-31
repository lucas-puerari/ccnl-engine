"""The patron saint's day in a maternity leave, for the operaie alone (Terme)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.absence.insured.holiday.rules import leave_holidays
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.holiday.category.rules import (
    HOLIDAY_CATEGORY_UNKNOWN,
    category_holidays,
)
from italian_payroll_engine.sickness.holiday.rules import covered_holidays
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_ID = "aziende-termali-federterme"
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_SPAN = (date(2026, 3, 1), date(2026, 3, 31))
_SAINT = date(2026, 3, 24)
_EMPLOYER = EmployerProfile(headcount=Headcount(20), patron_saint_day="03-24")


def _rules() -> MaternityRules:
    work = present(load_ccnl(_ID).work_rules)
    return present(present(work.insured_absence).maternity)


@pytest.mark.parametrize(
    ("category", "days", "asked"),
    [(_O, {_SAINT}, 0), (_I, set(), 0), (None, set(), 1)],
    ids=["operaia", "impiegata", "unknown"],
)
def test_the_day_is_of_the_category_the_clause_names(
    category: WorkerCategory | None, days: set[date], asked: int
) -> None:
    """Paid to the operaia, not to the impiegata, asked when not known."""
    found, issues = leave_holidays(_rules(), _SPAN, _EMPLOYER, category)

    assert found == days
    assert [i.code for i in issues] == [HOLIDAY_CATEGORY_UNKNOWN] * asked


def test_nothing_is_covered_without_the_clause_or_the_day() -> None:
    """No rules, no employer, or a leave without the day: no issue either."""
    assert leave_holidays(None, _SPAN, _EMPLOYER, None) == (frozenset(), ())
    assert leave_holidays(_rules(), _SPAN, None, None) == (frozenset(), ())
    april = (date(2026, 4, 1), date(2026, 4, 30))
    assert leave_holidays(_rules(), april, _EMPLOYER, None) == (frozenset(), ())


def test_the_category_picks_the_compulsory_leave_alone() -> None:
    """A category on the target of another leave is refused."""
    rules = _rules()
    for name in ("paternity_holiday", "parental_holiday"):
        with pytest.raises(ValueError, match="compulsory leave goes by category"):
            MaternityRules.model_validate({**rules.__dict__, name: rules.holiday})


def test_a_known_category_or_no_work_rules_leaves_no_day_open() -> None:
    """The days some categories have alone matter to an unknown one."""
    ccnl, calendar = load_ccnl(_ID), load_national_holidays()
    bare = ccnl.model_copy(update={"work_rules": None})

    def covered(rules: SicknessRules) -> frozenset[date]:
        return covered_holidays(rules, calendar, 2026, _EMPLOYER)

    assert category_holidays(ccnl, None, covered) == {
        _SAINT.replace(year=y)
        for y in (2024, 2025, 2026)
        if _SAINT.replace(year=y).weekday() != 6
    }
    assert category_holidays(ccnl, _O, covered) == frozenset()
    assert category_holidays(bare, None, covered) == frozenset()


def _leave(category: WorkerCategory | None) -> PeriodResult:
    hired = date(2018, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id=_ID,
                level_code="5",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=_EMPLOYER,
            facts=PeriodFacts(
                events=(MaternityLeaveEvent(date(2026, 2, 2), date(2026, 7, 2)),)
            ),
        )
    )


@pytest.mark.parametrize(
    ("category", "topped", "asked"), [(_O, True, 0), (_I, False, 0), (None, False, 1)]
)
def test_the_run_pays_or_asks_the_day(
    category: WorkerCategory | None, topped: bool, asked: int
) -> None:
    """The employer's part of the leave is the patron saint's day alone."""
    result = _leave(category)
    (found,) = (d for d in result.decisions if d.capability == "maternity_leave")

    assert (found.inputs["integration"] == Decimal("22.72")) is topped
    assert (found.inputs["integration"] == Decimal(0)) is not topped
    assert [i.code for i in result.issues].count(HOLIDAY_CATEGORY_UNKNOWN) == asked
