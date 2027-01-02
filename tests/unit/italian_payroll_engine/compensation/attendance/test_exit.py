"""Direct checks of the annual award in the last pay of a leaver."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.attendance.services import (
    attendance_award,
    attendance_issue,
)
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.inputs import (
    AnnualAttendance,
    EmploymentPeriod,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId, RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2020, 7, 1)
_JUNE = date(2026, 6, 30)
_UNSTATED = "attendance_award_at_exit_unstated"


def _context(
    ended: date | None = _JUNE,
    days: int | None = None,
    *,
    month: tuple[int, int] | None = None,
    hired: date = _HIRED,
    run: PayrollRun | None = None,
    state: PeriodState | None = None,
    vertical: bool = False,
) -> RunContext:
    """Build the context of a run, by default the one of the last month.

    Returns:
        The run context, without running payroll.
    """
    last = ended or _JUNE
    year, number = month or (last.year, last.month)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=year, month=number),
        payment_date=date(year, number, 27),
        ccnl_id="sanita-privata-aiop-aris",
        level_code="D",
        employment_period=EmploymentPeriod(hired, ended),
        roles=frozenset(),
        annual_attendance=None
        if days is None
        else AnnualAttendance(worked_days=days, protected_days=0),
        run=run,
        opening_state=state or PeriodState.zero(),
    )
    if vertical:
        request = replace(
            request,
            work_pattern=WorkPattern(tuple(map(Decimal, (6, 6, 6, 0, 0, 0, 0)))),
            weekly_hours=WeeklyHours(Decimal(18)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
            full_time_week_days=6,
        )
    return build_context(request, bundled_repository(), bundled_policies())


def _with_clause(ctx: RunContext, **changes: object) -> RunContext:
    """Change the award clause of the agreement.

    Returns:
        The context with the changed clause.
    """
    parameters = ctx.contract.ccnl.parameters
    assert parameters.attendance_award is not None
    clause = parameters.attendance_award.model_copy(update=changes)
    ccnl = ctx.contract.ccnl.model_copy(
        update={
            "parameters": parameters.model_copy(update={"attendance_award": clause})
        }
    )
    return replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))


def _codes(ctx: RunContext) -> list[str]:
    return [issue.code for issue in attendance_issue(ctx)]


@pytest.mark.parametrize(
    ("days", "gross"),
    [
        (0, 0),
        (228, 0),
        (229, 15),
        (257, 435),
        (258, 450),
        (259, 465),
        (267, 585),
        (268, 585),
        (365, 585),
    ],
)
def test_the_last_pay_holds_the_running_year(days: int, gross: int) -> None:
    """The arithmetic of July, on the days of the year that ends in June."""
    ctx = _context(days=days)
    assert attendance_award(ctx).amount == Decimal(gross)
    assert not attendance_issue(ctx)


def test_the_posting_cites_the_right_of_a_leaver() -> None:
    """Its own reason and source, with the bases of the July award."""
    ctx = _context(days=258)
    clause = ctx.contract.ccnl.parameters.attendance_award
    assert clause is not None
    assert clause.at_exit is not None
    paid = attendance_award(ctx)
    (decision,) = paid.decisions
    assert decision.reason_code == "attendance_award_paid_at_exit"
    assert decision.source == clause.at_exit.location
    assert decision.source != clause.provenance.location
    assert decision.amount == paid.items[0].amount == Decimal(450)
    assert paid.taxed == (True, True, True)


def test_unstated_days_give_a_notice_and_no_amount() -> None:
    """It names the field and the days, and does not stop the pay."""
    ctx = _context()
    clause = ctx.contract.ccnl.parameters.attendance_award
    assert clause is not None
    assert clause.at_exit is not None
    assert not attendance_award(ctx).items
    assert attendance_issue(ctx) == (
        CalculationIssue(
            code=_UNSTATED,
            message=(
                "the last pay holds no attendance award: state in "
                "PeriodFacts.annual_attendance the actual and protected days "
                "from 2025-07-01 to 2026-06-30; a count above 365 is taken as "
                "that of another year"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=clause.at_exit.location,
            fact="annual_attendance",
            capability="base_salary",
            blocks=False,
        ),
    )


def test_an_exit_in_july_takes_the_year_just_ended() -> None:
    """The same award as in service; unstated days no longer block the pay."""
    ended = date(2026, 7, 1)
    assert attendance_award(_context(ended, 258)).amount == Decimal(450)
    assert _codes(_context(ended)) == [_UNSTATED]
    assert _codes(_context(None, month=(2026, 7))) == ["annual_attendance_unknown"]


def test_a_year_too_short_to_earn_needs_no_count() -> None:
    """228 days elapsed earn nothing whatever is stated; 229 may earn."""
    for days, notice in ((228, []), (229, [_UNSTATED])):
        ctx = _context(hired=_JUNE - timedelta(days=days - 1))
        assert _codes(ctx) == notice
        assert not attendance_award(ctx).items


def test_a_hire_in_the_award_month_owes_no_year() -> None:
    """Hired and ended in July: no year has ended, nothing to state."""
    ctx = _context(date(2026, 7, 31), hired=date(2026, 7, 2))
    assert not attendance_issue(ctx)
    assert not attendance_award(ctx).items


def test_a_count_of_another_year_is_not_paid_twice() -> None:
    """Facts repeated by a plan: 258 and 129 days were paid in July.

    Until 30 November no count can earn, so nothing is to be stated.
    """
    for days, vertical in ((258, False), (129, True), (None, True)):
        ctx = _context(date(2026, 11, 30), days, vertical=vertical)
        assert not attendance_issue(ctx)
        assert not attendance_award(ctx).items


@pytest.mark.parametrize(
    ("days", "gross", "codes"),
    [
        (114, 0, []),
        (115, 15, []),
        (129, 225, []),
        (184, 300, []),
        (185, 0, [_UNSTATED]),
        (None, 0, [_UNSTATED]),
    ],
)
def test_a_season_from_july_to_december_earns_its_award(
    days: int | None, gross: int, codes: list[str]
) -> None:
    """Six active months halve the thresholds, not the 184 days worked in."""
    ctx = _context(date(2026, 12, 31), days)
    pattern = WorkPattern(None, frozenset(range(7, 13)))
    ctx = replace(ctx, request=replace(ctx.request, work_pattern=pattern))
    assert attendance_award(ctx).amount == Decimal(gross)
    assert _codes(ctx) == codes


@pytest.mark.parametrize(("days", "gross"), [(181, 300), (182, 0)])
def test_a_season_counts_only_its_own_months(days: int, gross: int) -> None:
    """Active from January to June: 181 days of the 365 elapsed on 30 June."""
    ctx = _context(days=days)
    pattern = WorkPattern(None, frozenset(range(1, 7)))
    ctx = replace(ctx, request=replace(ctx.request, work_pattern=pattern))
    assert attendance_award(ctx).amount == Decimal(gross)
    assert _codes(ctx) == ([] if gross else [_UNSTATED])


@pytest.mark.parametrize(("protected", "codes"), [(94, []), (95, [_UNSTATED])])
def test_protected_days_count_towards_the_limit(
    protected: int, codes: list[str]
) -> None:
    """Hired 294 days before: 200 worked days leave room for 94 protected."""
    ctx = _context(hired=date(2025, 9, 10))
    stated = AnnualAttendance(worked_days=200, protected_days=protected)
    ctx = replace(ctx, request=replace(ctx.request, annual_attendance=stated))
    assert _codes(ctx) == codes


def test_an_agreement_without_proration_counts_every_day() -> None:
    """The thresholds and the limit are then those of full time."""
    ctx = _context(days=258, vertical=True)
    parameters = ctx.contract.ccnl.parameters.model_copy(
        update={"presence_part_time_proration": False}
    )
    ccnl = ctx.contract.ccnl.model_copy(update={"parameters": parameters})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    assert attendance_award(ctx).amount == Decimal(450)


@pytest.mark.parametrize(
    ("days", "gross", "codes"),
    [(147, "300", []), (148, "0", [_UNSTATED])],
    ids=["equal", "one-above"],
)
def test_the_largest_count_of_the_year(days: int, gross: str, codes: list[str]) -> None:
    """Hired 294 days before: a half-time vertical worker has 147 at most."""
    ctx = _context(days=days, hired=date(2025, 9, 10), vertical=True)
    assert attendance_award(ctx).amount == Decimal(gross)
    assert _codes(ctx) == codes


def test_outside_the_last_pay_nothing_is_due() -> None:
    """In service, another month, the same month of another year, no right."""
    june = _context(days=258)
    earlier = replace(june.request, period_id=PeriodId(year=2025, month=6))
    for ctx in (
        _context(None, 258),
        _context(_JUNE, 258, month=(2026, 5)),
        replace(june, request=earlier),
        _with_clause(_context(days=258), at_exit=None),
    ):
        assert not attendance_award(ctx).items
        assert not attendance_issue(ctx)


def test_without_an_employment_period_nothing_is_due() -> None:
    """The engine does not know of an exit."""
    ctx = _context(days=258)
    ctx = replace(ctx, request=replace(ctx.request, employment_period=None))
    assert not attendance_award(ctx).items
    assert not attendance_issue(ctx)


def test_the_right_starts_on_the_effective_day() -> None:
    """An exit on that day is covered, one the day before is not."""
    ctx = _context(days=258)
    for start, gross in ((_JUNE, 450), (_JUNE + timedelta(days=1), 0)):
        changed = _with_clause(ctx, effective_from=start)
        assert attendance_award(changed).amount == Decimal(gross)


def test_only_one_run_of_the_last_month_pays() -> None:
    """A termination run pays when the regular run of June is not closed."""
    run = PayrollRun(RunKind.TERMINATION, month=6, year=2026)
    zero = PeriodState.zero()
    regular = PayrollRun.regular(2026, 6).identifier
    closed = replace(zero, accrual=replace(zero.accrual, competence_runs=(regular,)))
    assert attendance_award(_context(days=258, run=run)).amount == Decimal(450)
    after = _context(days=258, run=run, state=closed)
    assert not attendance_award(after).items
    assert not attendance_issue(after)
