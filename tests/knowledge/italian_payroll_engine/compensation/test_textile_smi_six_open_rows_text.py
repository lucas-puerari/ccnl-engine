"""Four signed SMI clauses, priced from their own text and stated worker facts.

Renewal p. 37 sets level 3 at EUR 1,853.17 from January 2026. Signed
2022 p. 215 preserves each clerk's historic increments in figures, including
fractions: EUR 20 in the stated personnel record remains EUR 20, not twelve
new increments. On p. 151 boiler preparation and shutdown count as work:
two ordinary hours are 2 x 1,853.17 / 173 = EUR 21.42 (art. 45 p. 67).
Art. 84 p. 91 pays lodged custodians ordinary hours to weekly hour 72:
72 / 40 x 1,853.17 = EUR 3,335.71 per month; hour 73 adds
1,853.17 / 173 x 1.35 = EUR 14.46. The worker's twelve-month 48-hour
mean is attested by the caller, not inferred from a single week.
Renewal p. 38 grants EUR 200 welfare in 2026, 1/12 per service month
of at least 15 days, and pro rata for part time. July 18 to December 31
is five counted months: 200 x 5 / 12 x 20 / 40 = EUR 41.67.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.welfare.rules import welfare_issue
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(
    *,
    role: str | None = None,
    week: int = 40,
    seniority: SeniorityFact | None = None,
) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=(
            WorkerCategory.IMPIEGATO
            if seniority is not None
            else WorkerCategory.OPERAIO
        ),
        roles=frozenset({role}) if role else frozenset(),
        weekly_hours=WeeklyHours(Decimal(week)),
        full_time_weekly_hours=WeeklyHours(Decimal(week)),
        seniority=seniority or new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def test_preserved_historical_amount() -> None:
    """The caller's preserved twenty euros do not become twelve new scatti."""
    fact = SeniorityFact(
        months=561,
        as_of=date(2026, 3, 1),
        source=SenioritySource.PAYSLIP,
        earned=EarnedIncrements(12, Decimal("20.00")),
    )
    result = regular_period(employment=_worker(seniority=fact), year=2026, month=3)
    assert result.period_gross == Decimal("1873.17")


def test_boiler_preparation_is_ordinary() -> None:
    """Preparation and shutdown count as two hours, with no overtime uplift."""
    result = regular_period(
        employment=_worker(role="steam_boiler_operator"),
        year=2026,
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal(2), multiplier=Decimal(1)),),
    )
    assert [
        decision.amount
        for decision in result.decisions
        if decision.capability == "overtime"
        and decision.rule == "request:events[0].OvertimeEvent"
    ] == [Decimal("21.42")]


def test_housed_custodian_has_seventy_two_ordinary_hours() -> None:
    """Lodging is a caller-known duty; hour 73 is no longer ordinary."""
    worker = _worker(role="discontinuous_with_lodging", week=72)
    regular = regular_period(employment=worker, year=2026, month=3)
    assert regular.period_gross == Decimal("3335.71")
    extra = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                date(2026, 3, 10), Decimal(1), weekly_hours_before=Decimal(72)
            ),
        ),
    )
    assert sum(
        (item.amount for item in extra.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("14.46")


def _welfare_result(
    started: date,
    contract: Permanent | FixedTerm,
    *,
    year: int = 2026,
    probation: date | None = None,
) -> PeriodResult:
    """Run the annual notice for a worker with twenty of forty weekly hours.

    Returns:
        The December payroll result containing the non-cash credit notice.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 12),
            payment_date=date(year, 12, 27),
            employment=Employment(
                ccnl_id="tessile-smi",
                level_code="3",
                contract_type=contract,
                employment_period=EmploymentPeriod(started, probation_until=probation),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
        )
    )


def test_welfare_is_prorated_for_service_and_part_time() -> None:
    """Five months at half time give EUR 41.67; July 17 counts, July 18 not."""
    result = _welfare_result(date(2026, 7, 18), Permanent())
    messages = [
        issue.message for issue in result.issues if issue.code == "welfare_credit_due"
    ]
    assert len(messages) == 1
    assert "41.67 euro of welfare available for 2026" in messages[0]
    assert not [item for item in result.pay_items if "welfare" in item.item_id]
    boundary = _welfare_result(date(2026, 7, 17), Permanent())
    assert any(
        "50.00 euro of welfare available for 2026" in issue.message
        for issue in boundary.issues
        if issue.code == "welfare_credit_due"
    )


def _welfare_notice(
    year: int, probation: date | None = None, *, month: int = 12
) -> str | None:
    """Check the yearly clause without a tax bundle for historical years.

    Returns:
        The non-cash notice, or None in probation.
    """
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(ccnl=load_ccnl("tessile-smi")),
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                period_id=PeriodId(year, month),
                employment_period=EmploymentPeriod(
                    date(year, 1, 1), probation_until=probation
                ),
                contract_type=Permanent(),
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                events=(),
            ),
        ),
    )
    issue = welfare_issue(ctx)
    return None if issue is None else issue.message


def test_welfare_outside_signed_years_and_before_december() -> None:
    """R 38: no EUR 200 in 2023 or 2027; December is the grant deadline."""
    assert _welfare_notice(2023) is None
    assert _welfare_notice(2027) is None
    assert _welfare_notice(2024, month=11) is None


@pytest.mark.parametrize("year", [2024, 2025, 2026])
def test_welfare_each_signed_year_and_probation(year: int) -> None:
    """R 38: 200 x 12/12 x 20/40 = 100 EUR; probation owes zero.

    The non-cash EUR 100 is excluded from gross and TFR; the employer must
    confirm whether the worker was on unpaid leave on 31 December.
    """
    notice = _welfare_notice(year)
    assert f"100.00 euro of welfare available for {year}" in (notice or "")
    assert f"unpaid leave on {year}-12-31" in (notice or "")
    assert _welfare_notice(year, date(year, 12, 31)) is None
    assert _welfare_notice(year, date(year, 12, 30)) is not None
    if year == 2026:
        result = _welfare_result(date(year, 1, 1), Permanent())
        assert not [i for i in result.pay_items if "welfare" in i.item_id]


def test_welfare_fixed_term_requires_six_months() -> None:
    """A five-month agreed term owes zero; six months may cross the year end."""
    short = _welfare_result(date(2026, 8, 1), FixedTerm(planned_months=5))
    assert not [i for i in short.issues if i.code == "welfare_credit_due"]
    long = _welfare_result(date(2026, 8, 1), FixedTerm(planned_months=6))
    assert any(
        "41.67 euro of welfare available for 2026" in issue.message
        for issue in long.issues
        if issue.code == "welfare_credit_due"
    )
