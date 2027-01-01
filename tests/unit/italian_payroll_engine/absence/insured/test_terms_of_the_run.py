"""The terms of the insured absences read from the run itself.

The employment period, the part-time ratio, the ruleset that names the rule, a
CCNL without work rules, and who pays a seasonal worker.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, WeeklyHours
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.context.services import RunContext

_EMPLOYED = EmploymentPeriod(date(2026, 1, 1), None)


def _context(
    rest: Weekday = Weekday.SUNDAY,
    ccnl_id: str = "turismo-federalberghi",
    level_code: str = "4",
) -> RunContext:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=11),
        payment_date=date(2026, 11, 27),
        ccnl_id=ccnl_id,
        level_code=level_code,
        employer=EmployerProfile(headcount=Headcount(10)),
        seniority=new_hire(),
        tfr_treasury_fund=False,
        pension_fund=NoPensionFund(),
        run=PayrollRun(run_kind=RunKind.REGULAR, month=11, year=2026),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employment_period=_EMPLOYED,
        weekly_rest_day=rest,
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _with(ctx: RunContext, **changes: object) -> RunContext:
    ccnl: CCNL = ctx.contract.ccnl.model_copy(update=changes)
    return replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))


def test_the_period_and_the_part_time_of_the_request() -> None:
    """Twenty hours of forty."""
    terms = insured_terms(_context())

    assert terms.period == _EMPLOYED
    assert terms.part_time == Decimal("0.5")
    assert terms.seniority == new_hire()


@pytest.mark.parametrize(
    ("ccnl_id", "level", "extra"),
    [
        ("turismo-federalberghi", "4", "2"),
        ("cooperative-sociali", "C1", "1.5"),
        ("metalmeccanico-federmeccanica", "C3", "1"),
    ],
    ids=["fourteen", "thirteen-and-a-half", "thirteen"],
)
def test_the_extra_months_of_the_ccnl(ccnl_id: str, level: str, extra: str) -> None:
    """A half quattordicesima counts for its half (Cooperative art. 79 bis)."""
    pay = insured_terms(_context(ccnl_id=ccnl_id, level_code=level)).pay

    assert present(pay).extra_months == Decimal(extra)


def test_the_rule_is_named_by_the_ruleset() -> None:
    """The id of the ruleset, not one made from the CCNL."""
    ctx = _context()
    ruleset = present(ctx.contract.ccnl.ruleset).model_copy(update={"id": "another"})
    ruleset = ruleset.model_copy(update={"version": "2026.1"})

    terms = insured_terms(_with(ctx, ruleset=ruleset))

    assert terms.rule == "another:work_rules.insured_absence"
    assert terms.rule_version == "2026.1"


def test_a_ccnl_without_work_rules_has_no_clause() -> None:
    """No rules, no hourly parental leave and no holiday to pay."""
    terms = insured_terms(_with(_context(Weekday.MONDAY), work_rules=None))
    bare = insured_terms(_with(_context(Weekday.MONDAY), work_rules=None, ruleset=None))

    assert terms.rules is None
    assert terms.hourly_clause is None
    assert terms.sunday_holidays == frozenset()
    assert terms.source is None
    assert bare.rule_version == "2026"


@pytest.mark.parametrize(
    ("rest", "sundays"),
    [(Weekday.SUNDAY, set()), (Weekday.MONDAY, {date(2026, 11, 1)})],
    ids=["rest-on-sunday", "rest-on-monday"],
)
def test_the_sundays_of_the_injury_clause(rest: Weekday, sundays: set[date]) -> None:
    """1 November is a day of work for who rests on Monday."""
    found = insured_terms(_context(rest)).sunday_holidays
    assert {day for day in found if day.year == 2026 and day.month == 11} == sundays


def test_the_clause_read_tells_what_to_ask_about_the_payer() -> None:
    """Turismo states who pays a seasonal worker: a fact of the contract is missing."""
    terms = replace(insured_terms(_context()), seasonal_direct=None)
    (notice,) = terms.payer("maternity_leave")
    assert notice.fact == "peak_period"
    assert notice.capability == "maternity_leave"

    (unread,) = replace(terms, rules=None).payer("maternity_leave")
    assert unread.fact is None
