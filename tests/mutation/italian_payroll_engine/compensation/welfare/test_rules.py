"""The January notice of the welfare of the year (Autoscuole art. 51)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.welfare.rules import (
    _fixed_term_end,
    _too_short,
    welfare_issue,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import WelfareEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = EmploymentPeriod(date(2025, 6, 1))


def _context(
    period: EmploymentPeriod | None = _HIRED,
    contract: Permanent | FixedTerm | None = None,
    ccnl_id: str = "autoscuole-unasca",
    month: tuple[int, int] = (2026, 1),
    kind: RunKind = RunKind.REGULAR,
    given: tuple[str, ...] = (),
    hours: tuple[int, int] = (38, 38),
) -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl(ccnl_id)),
            run_kind=kind,
            request=SimpleNamespace(
                period_id=PeriodId(*month),
                employment_period=period,
                contract_type=contract or Permanent(),
                weekly_hours=ContributableHours(Decimal(hours[0])),
                full_time_weekly_hours=ContributableHours(Decimal(hours[1])),
                events=tuple(
                    WelfareEvent(date(2026, 1, 9), Decimal(amount)) for amount in given
                ),
            ),
        ),
    )


def test_the_notice() -> None:
    """It names the value and the year and blocks nothing."""
    issue = welfare_issue(_context())

    assert issue is not None
    assert (issue.code, issue.capability) == ("welfare_credit_due", "welfare")
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.FINAL,
        IssueCause.CONDITION,
        False,
    )
    assert issue.message == (
        "the CCNL has the employer make 200.00 euro of welfare available for "
        "2026, once the probation is over: it is no sum of the payslip and the "
        "run posts nothing; state the benefits given as WelfareEvent"
    )
    assert issue.source is not None
    assert issue.source.page == "60"


@pytest.mark.parametrize(
    ("context", "due"),
    [
        (_context(EmploymentPeriod(date(2026, 1, 1))), True),
        (_context(EmploymentPeriod(date(2026, 1, 2))), False),
        (_context(None), True),
        (_context(month=(2026, 2)), False),
        (_context(month=(2021, 1)), False),
        (_context(kind=RunKind.THIRTEENTH), False),
        (_context(ccnl_id="commercio-confcommercio"), False),
        (_context(given=("100", "99.99")), True),
        (_context(given=("100", "100")), False),
    ],
    ids=[
        "hired-1-january",
        "hired-2-january",
        "hire-unknown",
        "february",
        "before-2022",
        "thirteenth",
        "other-ccnl",
        "less-given",
        "given",
    ],
)
def test_when_it_is_due(context: RunContext, due: bool) -> None:
    """The regular January run of a worker in service, until it is given."""
    assert (welfare_issue(context) is not None) is due


@pytest.mark.parametrize(
    ("contract", "ended", "due"),
    [
        (FixedTerm(term_ends_on=date(2026, 3, 31)), None, True),
        (FixedTerm(term_ends_on=date(2026, 3, 30)), None, False),
        (FixedTerm(planned_months=10), None, True),
        (FixedTerm(planned_months=9), None, False),
        (FixedTerm(), None, True),
        (FixedTerm(term_ends_on=date(2026, 12, 31)), date(2026, 1, 31), False),
        (Permanent(), date(2026, 1, 31), True),
    ],
    ids=[
        "to-31-march",
        "to-30-march",
        "ten-months",
        "nine-months",
        "end-unknown",
        "ended-early",
        "permanent",
    ],
)
def test_a_fixed_term_needs_three_months_of_the_year(
    contract: Permanent | FixedTerm, ended: date | None, due: bool
) -> None:
    """Hired on 1 June 2025: ten months end on 31 March, nine on 28 February."""
    period = EmploymentPeriod(date(2025, 6, 1), ended)
    assert (welfare_issue(_context(period, contract)) is not None) is due


def test_a_fixed_term_without_a_hire_date() -> None:
    """An unknown hire leaves the length unknown: the notice stands."""
    assert welfare_issue(_context(None, FixedTerm(planned_months=1))) is not None


def _fism(
    month: int,
    hired: date | None = date(2020, 1, 1),
    ended: date | None = None,
    contract: Permanent | FixedTerm | None = None,
    hours: tuple[int, int] = (38, 38),
    year: int = 2026,
) -> str | None:
    period = None if hired is None else EmploymentPeriod(hired, ended)
    issue = welfare_issue(
        _context(period, contract, "scuole-materne-fism", (year, month), hours=hours)
    )
    return None if issue is None else issue.message.split(" euro")[0].split()[-1]


def test_a_credit_of_the_end_of_the_year() -> None:
    """FISM art. 45: December, or the month of leaving from September."""
    assert _fism(12) == "100.00"
    assert _fism(12, None) == "100.00"
    assert _fism(12, date(2026, 12, 31)) == "100.00"
    assert [_fism(month) for month in (1, 8, 9, 11)] == [None] * 4
    assert _fism(9, ended=date(2026, 9, 1)) == "100.00"
    assert _fism(8, ended=date(2026, 8, 31)) is None
    assert _fism(9, ended=date(2026, 10, 31)) is None
    assert _fism(9, ended=date(2027, 9, 30)) is None
    assert _fism(12, year=2027) == "100.00"
    assert _fism(12, year=2028) is None
    assert _fism(12, year=2025) is None


def test_a_credit_in_proportion_to_the_hours() -> None:
    """A third of the hours is 33.33; Autoscuole pays the whole."""
    whole = welfare_issue(_context(hours=(12, 36)))

    assert _fism(12, hours=(12, 36)) == "33.33"
    assert whole is not None
    assert "make 200.00 euro" in whole.message


@pytest.mark.parametrize(
    ("hired", "ended", "term", "due"),
    [
        (date(2026, 10, 1), None, date(2027, 6, 30), True),
        (date(2026, 10, 2), None, date(2027, 6, 30), False),
        (date(2026, 10, 1), None, None, True),
        (date(2026, 10, 2), None, None, False),
        (date(2025, 9, 1), date(2026, 12, 1), date(2026, 12, 1), True),
    ],
)
def test_a_fixed_term_is_counted_within_the_year(
    hired: date, ended: date | None, term: date | None, due: bool
) -> None:
    """Three months to 31 December, whatever is left of the term."""
    value = _fism(12, hired, ended, FixedTerm(renewals=0, term_ends_on=term))

    assert (value is not None) is due


def test_a_fixed_term_that_ends_in_september() -> None:
    """Three months to its last day, not one less."""
    contract = FixedTerm(renewals=0, term_ends_on=date(2026, 9, 30))

    assert _fism(9, date(2026, 7, 1), date(2026, 9, 30), contract) == "100.00"
    assert _fism(9, date(2026, 7, 2), date(2026, 9, 30), contract) is None


@pytest.mark.parametrize(
    ("probation", "expected"), [(date(2026, 12, 30), True), (date(2026, 12, 31), False)]
)
def test_ordinary_january_notice_checks_probation_by_year_end(
    probation: date, expected: bool
) -> None:
    """The general credit allows probation to end later than January 1."""
    period = EmploymentPeriod(date(2025, 12, 31), probation_until=probation)
    assert (welfare_issue(_context(period)) is not None) is expected


def test_planned_duration_and_last_day_before_the_next_month() -> None:
    """Six planned months end on June 30 and qualify despite an early exit."""
    hire = date(2026, 1, 1)
    contract = FixedTerm(planned_months=6)
    assert _fixed_term_end(contract, EmploymentPeriod(hire)) == date(2026, 6, 30)
    ctx = _context(EmploymentPeriod(hire, date(2026, 3, 31)), contract, "tessile-smi")
    clause = ctx.contract.ccnl.parameters.welfare_credit
    assert clause is not None
    assert not _too_short(ctx.request, clause, hire)


def test_a_december_check_with_no_day_checks_the_first_and_notifies_in_january() -> (
    None
):
    """On the assumed Dec 1 check, a Dec 2 hire fails and a Dec 1 hire passes."""
    for day, expected in ((1, True), (2, False)):
        period = EmploymentPeriod(date(2026, 12, day))
        ctx = _context(period)
        ccnl = ctx.contract.ccnl
        clause = ccnl.parameters.welfare_credit
        assert clause is not None
        clause = clause.model_copy(update={"eligibility_month": 12})
        raw = cast("SimpleNamespace", ctx)
        raw.contract.ccnl = ccnl.model_copy(
            update={
                "parameters": ccnl.parameters.model_copy(
                    update={"welfare_credit": clause}
                )
            }
        )
        assert (welfare_issue(ctx) is not None) is expected


def test_explicit_eligibility_date_caps_fixed_term_service() -> None:
    """Three months from May 1 reach July 31, one day after the July 30 check."""
    clause = load_ccnl("studi-professionali-confprofessioni").parameters.welfare_credit
    assert clause is not None
    ctx = _context(EmploymentPeriod(date(2027, 5, 1)), FixedTerm(), month=(2027, 8))
    assert not _too_short(ctx.request, clause, date(2027, 1, 1))
    assert _too_short(
        ctx.request, clause.model_copy(update={"eligibility_day": 30}), date(2027, 1, 1)
    )


def test_missing_part_time_denominator_does_not_double_the_award() -> None:
    """A 100 euro credit is covered by 100 already given without a fraction."""
    ctx = _context(ccnl_id="scuole-materne-fism", month=(2026, 12), given=("100",))
    cast("SimpleNamespace", ctx).request.full_time_weekly_hours = None
    assert welfare_issue(ctx) is None


@pytest.mark.parametrize(
    ("period", "value"),
    [
        (None, "200.00"),
        (EmploymentPeriod(date(2020, 1, 1)), "200.00"),
        (EmploymentPeriod(date(2026, 7, 1)), "100.00"),
        (EmploymentPeriod(date(2026, 7, 17)), "100.00"),
        (EmploymentPeriod(date(2026, 7, 18)), "83.33"),
        (EmploymentPeriod(date(2020, 1, 1), date(2026, 9, 15)), "150.00"),
        (EmploymentPeriod(date(2020, 1, 1), date(2026, 9, 14)), "133.33"),
    ],
    ids=[
        "hire-unknown",
        "whole-year",
        "six-months",
        "fifteen-days-of-july",
        "fourteen-days-of-july",
        "left-on-15-september",
        "left-on-14-september",
    ],
)
def test_a_credit_in_proportion_to_the_months_of_service(
    period: EmploymentPeriod | None, value: str
) -> None:
    """Tessile SMI: a twelfth of 200 euro for each month of 15 days or more."""
    month = 12 if period is None or period.ended_on is None else period.ended_on.month

    issue = welfare_issue(_context(period, ccnl_id="tessile-smi", month=(2026, month)))

    assert issue is not None
    assert f"make {value} euro" in issue.message
