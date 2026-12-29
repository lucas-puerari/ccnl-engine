"""Art. 51, signed 2022 PDF p. 70: return after six months of replacement.

The 2024 renewal ERN table p. 37 sets March 2026 level 3 at EUR 1,853.17
and level 4 at EUR 1,938.95. Half the difference is EUR 42.89/month,
so the replacement veteran earns EUR 1,896.06 before other elements.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.duties.rules import duties_rules
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.duties.inputs import HigherDuties
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

pytestmark = pytest.mark.census("tessile-smi")


def _result(
    duties: HigherDuties | tuple[HigherDuties, ...],
    seniority: SeniorityFact | None = None,
    *,
    level: str = "3",
    hours: Decimal | None = None,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code=level,
            weekly_hours=None if hours is None else WeeklyHours(hours),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2024, 1, 1), None),
            higher_duties=duties if isinstance(duties, tuple) else (duties,),
            seniority=seniority,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _base(duties: HigherDuties) -> Decimal:
    result = _result(duties)
    return sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, BaseSalaryEarning)
            or (
                isinstance(item, FixedAllowanceEarning)
                and item.allowance_code == "REPLACEMENT_RETENTION"
            )
        ),
        Decimal(0),
    )


def test_retained_half_after_six_month_replacement() -> None:
    """The returning replacement keeps half the higher pay difference.

    2022 p. 70: return to earlier duties after six months replacing an
    absent worker with diritto alla conservazione del posto retains half
    the ERN and collective company pay gap. With no company elements,
    1853.17 + (1938.95 - 1853.17) / 2 = 1896.06.
    """
    assert _base(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), True)
    ) == Decimal("1896.06")


def test_retention_uses_level_difference_not_seniority() -> None:
    """The art. 51 ERN gap stays EUR 85.78 even after a seniority step."""
    result = _result(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), True),
        SeniorityFact.since(date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, FixedAllowanceEarning)
            and item.allowance_code == "REPLACEMENT_RETENTION"
        ),
        Decimal(0),
    ) == Decimal("42.89")


def test_no_retention_before_six_months() -> None:
    """January 1 through June 29 is short of six months."""
    assert _base(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 29), True)
    ) == Decimal("1853.17")


def test_no_retention_without_absent_worker() -> None:
    """The right requires replacing a protected absent worker."""
    assert _base(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), False)
    ) == Decimal("1853.17")


def test_retention_refuses_invalid_higher_level() -> None:
    """A qualifying replacement must identify an existing higher level."""
    with pytest.raises(InvalidInputError):
        _base(HigherDuties("missing", date(2025, 1, 1), date(2025, 6, 30), True))


def test_retention_refuses_lower_level() -> None:
    """Point 2: half (EUR 1,760.02 - 1,853.17) is negative, so pay zero."""
    assert _base(
        HigherDuties("2", date(2025, 1, 1), date(2025, 6, 30), True)
    ) == Decimal("1853.17")


@pytest.mark.parametrize(
    ("hours", "expected"),
    [(None, "85.78"), (Decimal(20), "42.89")],
)
def test_active_duties_add_minimum_gap_above_four_steps(
    hours: Decimal | None, expected: str
) -> None:
    """Four steps remain payable alongside the entire higher minimum gap."""
    # R p37: 1,938.95 - 1,853.17 = 85.78 at 40h; at 20h, 42.89.
    # T p68: four steps are 4 x 7.75 = 31.00, kept in own pay, not
    # deducted from that gap (old non-replacement calculation: 54.78/27.39).
    result = _result(
        HigherDuties("4", date(2026, 3, 1), date(2026, 3, 31)),
        SeniorityFact.since(date(2017, 1, 1), SenioritySource.EMPLOYER_RECORDS),
        hours=hours,
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, FixedAllowanceEarning)
            and item.allowance_code == "HIGHER_DUTIES"
        ),
        Decimal(0),
    ) == Decimal(expected)


def test_promoted_worker_has_no_retained_line_or_rule() -> None:
    """The level 4 minimum is EUR 1,938.95: half of (1,938.95 - 1,938.95) is zero."""
    result = _result(
        HigherDuties("4", date(2025, 1, 1), date(2025, 6, 30), True), level="4"
    )
    assert not any(
        isinstance(item, FixedAllowanceEarning)
        and item.allowance_code == "REPLACEMENT_RETENTION"
        for item in result.pay_items
    )


def test_retention_rule_only_when_a_positive_line_is_due() -> None:
    """Six months pays EUR 42.89; five months or an equal-level promotion pays zero."""
    ccnl = bundled_repository().load_ccnl("tessile-smi")
    start = date(2025, 1, 1)
    for level, end, worker_level, due in (
        ("4", date(2025, 6, 30), "3", True),
        ("4", date(2025, 5, 31), "3", False),
        ("4", date(2025, 6, 30), "4", False),
        ("2", date(2025, 6, 30), "3", False),
    ):
        request = PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="tessile-smi",
            level_code=worker_level,
            category=WorkerCategory.OPERAIO,
            higher_duties=(HigherDuties(level, start, end, True),),
        )
        assert (
            any(
                "replacement_retention" in name
                for name, _ in duties_rules(request, ccnl)
            )
            is due
        )


def test_second_completed_replacement_takes_the_latest_difference() -> None:
    """After 6 months at level 5, half its EUR 184.79 gap from level 3 is EUR 92.40."""
    first = HigherDuties("4", date(2024, 1, 1), date(2024, 6, 30), True)
    second = HigherDuties("5", date(2025, 1, 1), date(2025, 6, 30), True)
    result = _result((first, second))
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, FixedAllowanceEarning)
            and item.allowance_code == "REPLACEMENT_RETENTION"
        ),
        Decimal(0),
    ) == Decimal("92.40")


def test_no_retention_when_replacement_ends_this_month() -> None:
    """The retained amount starts after return, not during the replacement."""
    duties = HigherDuties("4", date(2025, 1, 1), date(2026, 3, 31), True)
    assert _base(duties) == Decimal("1853.17")
    assert sum(
        (
            item.amount
            for item in _result(
                duties,
                SeniorityFact.since(date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS),
            ).pay_items
            if isinstance(item, FixedAllowanceEarning)
            and item.allowance_code == "HIGHER_DUTIES"
        ),
        Decimal(0),
    ) == Decimal("85.78")
