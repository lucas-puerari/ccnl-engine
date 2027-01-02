"""Direct checks of annual award day bounds, due dates and postings."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.compensation.attendance.models import AttendanceAward
from italian_payroll_engine.compensation.attendance.services import (
    _clause_due,
    attendance_award,
    attendance_issue,
)
from italian_payroll_engine.compensation.presence.part_time.rules import presence_shares
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.inputs import (
    AnnualAttendance,
    EmploymentPeriod,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_AGREEMENT = "sanita-privata-aiop-aris"
_TARGET = AnnualAttendance(worked_days=256, protected_days=2)


def _context(
    month: int = 7,
    agreement: str = _AGREEMENT,
    attendance: AnnualAttendance | None = None,
    *,
    thirteenth: bool = False,
) -> RunContext:
    """Build the context without running payroll.

    Returns:
        The run context containing the resolved rule and stated facts.
    """
    year = 2026
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=year, month=month),
        payment_date=date(year, month, 27),
        ccnl_id=agreement,
        level_code="D" if agreement == _AGREEMENT else "IV",
        employment_period=EmploymentPeriod(date(2020, 7, 1)),
        roles=frozenset(),
        annual_attendance=attendance,
        run=PayrollRun.thirteenth(year, month) if thirteenth else None,
    )
    return build_context(request, bundled_repository(), bundled_policies())


def test_award_due_only_on_a_month_pay_run_in_the_effective_period() -> None:
    """No clause, different month, pre-effect and extra-month runs do not pay it."""
    july = _context()
    terms = replace(july.contract.tctx, competence=date(2020, 7, 31))
    earlier = replace(july, contract=replace(july.contract, tctx=terms))
    for ctx in (
        _context(agreement="terziario-confesercenti"),
        _context(month=6),
        earlier,
        _context(thirteenth=True),
    ):
        assert _clause_due(ctx) is None
        assert not attendance_issue(ctx)
        assert not attendance_award(ctx).items
    assert _clause_due(_context()) is not None


def test_target_is_taxable_and_missing_differs_from_zero() -> None:
    """A 256+2 day year earns 450; zero days are certified, not missing."""
    missing = _context()
    known_zero = _context(attendance=AnnualAttendance(worked_days=0, protected_days=0))
    clause = _clause_due(missing)
    assert clause is not None
    assert attendance_issue(missing) == (
        CalculationIssue(
            code="annual_attendance_unknown",
            message="State the actual and protected days of the attendance award year",
            status=CalculationStatus.INCOMPLETE,
            source=clause.provenance.location,
            fact="annual_attendance",
            capability="base_salary",
        ),
    )
    assert not attendance_award(missing).items
    assert not attendance_issue(known_zero)
    assert not attendance_award(known_zero).items
    paid = attendance_award(_context(attendance=_TARGET))
    assert paid.amount == Decimal(450)
    assert paid.taxed == (True, True, True)
    assert paid.entries[0].amount == paid.items[0].amount == Decimal(450)


def test_the_posting_and_its_decision_are_traceable() -> None:
    """A contract with no ruleset is identified by its slug and the year."""
    ctx = _context(attendance=_TARGET)
    clause = _clause_due(ctx)
    assert clause is not None
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    paid = attendance_award(replace(ctx, contract=replace(ctx.contract, ccnl=ccnl)))
    (item,), (entry,), (decision,) = paid.items, paid.entries, paid.decisions
    assert isinstance(item, FixedAllowanceEarning)
    assert (item.quantity, item.allowance_code, item.source) == (
        Decimal(1),
        "ATTENDANCE_AWARD",
        "Annual attendance award",
    )
    assert entry.policy_decision_id == "it/earning/ordinary"
    assert (decision.capability, decision.status, decision.reason_code) == (
        "base_salary",
        CalculationStatus.FINAL,
        "attendance_award_paid",
    )
    assert decision.rule == f"ccnl/{_AGREEMENT}:parameters.attendance_award"
    assert decision.rule_version == "2026"
    assert decision.source == clause.provenance.location
    assert decision.amount == Decimal(450)
    assert decision.inputs == {
        "worked_days": Decimal(256),
        "protected_days": Decimal(2),
        "day_share": Decimal(1),
        "hours_per_day_share": Decimal(1),
    }


def test_the_clause_applies_from_its_effective_day() -> None:
    """A competence day equal to the effective day is already covered."""
    ctx = _context()
    parameters = ctx.contract.ccnl.parameters
    assert parameters.attendance_award is not None
    for offset, due in ((0, True), (1, False)):
        start = ctx.contract.tctx.competence + timedelta(days=offset)
        clause = parameters.attendance_award.model_copy(
            update={"effective_from": start}
        )
        ccnl = ctx.contract.ccnl.model_copy(
            update={
                "parameters": parameters.model_copy(update={"attendance_award": clause})
            }
        )
        changed = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
        assert (_clause_due(changed) is not None) is due


@pytest.mark.parametrize(
    ("maximum", "share", "worked", "gross"),
    [
        (267, "0.25", 65, "112.50"),
        (265, "0.5", 200, "285.00"),
    ],
    ids=["target-64.5-is-65", "maximum-132.5-is-133"],
)
def test_half_a_day_of_a_prorated_threshold_rounds_up(
    maximum: int, share: str, worked: int, gross: str
) -> None:
    """Halves go up even when the whole day below is even."""
    clause = _clause_due(_context())
    assert clause is not None
    clause = AttendanceAward.model_validate({
        **clause.model_dump(),
        "maximum_days": maximum,
    })
    attendance = AnnualAttendance(worked_days=worked, protected_days=0)
    assert clause.amount(attendance, Decimal(share)) == Decimal(gross)


def test_counts_and_tariff_bounds_cannot_contradict_each_other() -> None:
    """Certified counts are disjoint, and the maximum cannot precede target days."""
    with pytest.raises(ValidationError, match="cannot exceed 366"):
        AnnualAttendance(worked_days=365, protected_days=2)
    clause = _clause_due(_context())
    assert clause is not None
    with pytest.raises(ValidationError, match="cannot be below"):
        AttendanceAward.model_validate({**clause.model_dump(), "maximum_days": 257})
    assert clause.amount(
        AnnualAttendance(worked_days=268, protected_days=0)
    ) == Decimal(585)


@pytest.mark.parametrize(
    ("days", "gross"),
    [
        (227, "0"),
        (228, "0"),
        (229, "7.50"),
        (257, "217.50"),
        (258, "225.00"),
        (259, "232.50"),
        (266, "285.00"),
        (267, "292.50"),
        (268, "292.50"),
    ],
)
def test_horizontal_award_changes_money_not_days(days: int, gross: str) -> None:
    """Use the unscaled day bands but half the annual award and daily rate."""
    ctx = _context(attendance=AnnualAttendance(worked_days=days - 2, protected_days=2))
    worker = replace(
        ctx.request,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert attendance_award(replace(ctx, request=worker)).amount == Decimal(gross)


@pytest.mark.parametrize(
    ("days", "gross"),
    [
        (113, "0"),
        (114, "0"),
        (115, "15.00"),
        (128, "210.00"),
        (129, "225.00"),
        (130, "240.00"),
        (133, "285.00"),
        (134, "300.00"),
        (135, "300.00"),
    ],
)
def test_vertical_award_rounds_half_day_up_and_uses_whole_daily_tariff(
    days: int, gross: str
) -> None:
    """Half of 258/267 rounds to 129/134, at 15 euros per adjusted day."""
    ctx = _context(attendance=AnnualAttendance(worked_days=days, protected_days=0))
    worker = replace(
        ctx.request,
        work_pattern=WorkPattern(tuple(map(Decimal, (6, 6, 6, 0, 0, 0, 0)))),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=6,
    )
    assert attendance_award(replace(ctx, request=worker)).amount == Decimal(gross)


@pytest.mark.parametrize(
    ("enabled", "week", "months", "full_days", "weekly", "days", "day_pay"),
    [
        (False, (3, 3, 3, 0, 0, 0, 0), None, 6, 9, "1", "1"),
        (True, None, None, None, 36, "1", "1"),
        (True, (3, 3, 3, 3, 3, 3, 0), None, 6, 18, "1", "0.5"),
        (True, (3, 3, 3, 0, 0, 0, 0), frozenset(range(1, 7)), 6, 9, "0.25", "0.5"),
        (True, None, frozenset(range(1, 7)), None, 36, "0.5", "1"),
        (True, (7, 7, 7, 0, 0, 0, 0), None, 6, 21, "0.5", "1"),
        (True, (3, 3, 3, 0, 0, 0, 0), None, None, 9, "0.5", "0.5"),
        (True, (4, 5, 0, 0, 0, 0, 0), None, 5, 9, "0.4", "0.625"),
    ],
)
def test_presence_shares_distinguish_days_hours_and_active_months(
    enabled: bool,
    week: tuple[int, ...] | None,
    months: frozenset[int] | None,
    full_days: int | None,
    weekly: int,
    days: str,
    day_pay: str,
) -> None:
    """Do not scale other contracts or double-count shortened days and weeks."""
    pattern = (
        WorkPattern(None if week is None else tuple(map(Decimal, week)), months)
        if week is not None or months is not None
        else None
    )
    request = replace(
        _context().request,
        work_pattern=pattern,
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=full_days,
    )
    result = presence_shares(enabled, request)
    assert result == (Decimal(days), Decimal(day_pay))


def test_presence_amount_is_scaled_by_hours_after_counting_actual_days() -> None:
    """Ten intensive days at 4.13 times 50% post 20.65, not 41.30."""
    request = replace(
        _context().request,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        roles=frozenset({"intensive_or_procedure_eligible"}),
        qualifying_presence_days={"INTENSIVE_OR_PROCEDURE_DAY": Decimal(10)},
    )
    paid = build_context(request, bundled_repository(), bundled_policies())
    assert [(a.code, value) for a, value in paid.chain.allowances] == [
        ("INTENSIVE_OR_PROCEDURE_DAY", Decimal("20.65")),
    ]
