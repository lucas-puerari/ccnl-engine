"""Direct cases for the working-time reduction bank."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock, patch

from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.reduction.models import (
    BankedReduction,
    ScheduleReduction,
)
from italian_payroll_engine.leave.reduction.services import (
    accrue_reduction,
    reduction_cashout_notice,
    reduction_rate,
    reduction_share,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.support import EMPLOYER


def test_annual_election_and_mandatory_period() -> None:
    """The bank is mandatory only during the stated period and on covered weeks."""
    provenance = RuleProvenance.model_validate({"status": "missing"})
    rule = BankedReduction(
        provenance=provenance,
        annual_hours=Decimal(24),
        excluded_weeks=(Decimal(36),),
        mandatory_from=2025,
        mandatory_through=2026,
        mandatory_hours=Decimal(18),
        weekly_role="weekly_rest",
        bank_role="bank_rest",
        schedules={
            "day_shift": ScheduleReduction(
                annual_hours=Decimal(11), provenance=provenance
            ),
        },
    )
    day = date(2026, 4, 30)
    request = PeriodCalculationRequest(PeriodId(2026, 4), day, "sample", "1", EMPLOYER)
    assert reduction_rate(rule, request) == (Decimal(18), ())
    shift = replace(request, roles=frozenset({"day_shift"}))
    assert reduction_rate(rule, shift) == (Decimal(11), ())
    assert reduction_rate(
        rule, replace(request, full_time_weekly_hours=WeeklyHours(Decimal(36)))
    ) == (Decimal(0), ())
    for year in (2024, 2027):
        ordinary = replace(
            request, period_id=PeriodId(year, 4), payment_date=date(year, 4, 30)
        )
        hours, issues = reduction_rate(rule, ordinary)
        assert hours == 24
        assert len(issues) == 1
        assert not issues[0].blocks
        banked = replace(ordinary, roles=frozenset({"bank_rest"}))
        assert reduction_rate(rule, banked) == (Decimal(24), ())
        elected = replace(ordinary, roles=frozenset({"weekly_rest"}))
        assert accrue_reduction(LeaveAccount(), rule, Mock(request=elected)) == (
            LeaveAccount(),
            (),
        )
    account, issues = accrue_reduction(LeaveAccount(), rule, Mock(request=request))
    assert not issues
    balance = account.balance(LeaveBucket.WORKING_TIME_REDUCTION, 2026)
    assert balance.accrued_twelfths == 18
    selective = rule.model_copy(update={"skip_wholly_unpaid_month": True})
    ctx = Mock(request=request)
    with patch(
        "italian_payroll_engine.leave.reduction.services.month_absences",
        return_value=Mock(share=Decimal(1)),
    ) as absences:
        assert accrue_reduction(LeaveAccount(), selective, ctx) == (LeaveAccount(), ())
        absences.return_value.share = Decimal("0.2")
        assert accrue_reduction(LeaveAccount(), selective, ctx) == (account, issues)


def test_service_and_part_time_share() -> None:
    """Fifteen days at half time in April are one quarter of a month."""
    day = date(2026, 4, 30)
    request = PeriodCalculationRequest(PeriodId(2026, 4), day, "sample", "1", EMPLOYER)
    assert reduction_share(request) == 1
    part = replace(
        request,
        employment_period=EmploymentPeriod(date(2026, 4, 11), date(2026, 4, 25)),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert reduction_share(part) == Decimal("0.25")
    idle = replace(part, work_pattern=WorkPattern(months=frozenset({5})))
    active = replace(part, work_pattern=WorkPattern(months=frozenset({4})))
    assert reduction_share(idle) == 0
    assert reduction_share(active) == Decimal("0.25")


def test_the_unused_hours_are_declared_at_exit() -> None:
    """62 twelfths are 5.17 paid hours; zero leaves no notice."""
    assert reduction_cashout_notice(Decimal(0)) == ()
    (notice,) = reduction_cashout_notice(Decimal(62))
    assert notice.code == "working_time_reduction_cashout_reading"
    assert notice.message == (
        "5.17 unused working-time reduction hours paid at ordinary hourly pay on "
        "exit: our reading of the agreement, which does not expressly "
        "settle this balance"
    )
    assert not notice.blocks
