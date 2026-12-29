"""Signed agricultural staff agreement, arts. 17, 22 and 56."""

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.events import HolidayWorkEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")
_ID = "impiegati-tecnici-agricoli"


def test_higher_duties() -> None:
    """Sixteen days at 1217.23 and ten at 1278.60: 1240.83 in all."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=_ID,
            level_code="6",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            month_segments=(
                MonthSegment(date(2026, 3, 1), "6"),
                MonthSegment(date(2026, 3, 10), "5"),
                MonthSegment(date(2026, 3, 21), "6"),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert sum(
        i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
    ) == Decimal("1240.84")


def _month(
    *, events: tuple[HolidayWorkEvent, ...] = (), recognised: date | None = None
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code="6",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                seniority=SeniorityFact.since(
                    recognised, SenioritySource.EMPLOYER_RECORDS
                )
                if recognised
                else None,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def test_former_festivities() -> None:
    """Rest by default; elect pay for San Giuseppe: 1217.23 / 26 = 46.82."""
    rest = _month()
    paid = _month(
        events=(HolidayWorkEvent(date(2026, 3, 19), supplement_amount=Decimal(0)),)
    )

    def quota(result: PeriodResult) -> Decimal:
        return sum(
            (
                i.amount
                for i in result.pay_items
                if i.item_id.startswith("further_holiday")
            ),
            Decimal(0),
        )

    assert quota(rest) == 0
    assert quota(paid) == Decimal("46.82")


def test_conventional_seniority() -> None:
    """One credited year yields the first biennial increment and longer notice."""
    assert (
        sum(
            (i.amount for i in _month().pay_items if i.item_id.startswith("seniority")),
            Decimal(0),
        )
        == 0
    )
    assert sum(
        (
            i.amount
            for i in _month(recognised=date(2024, 1, 1)).pay_items
            if i.item_id.startswith("seniority")
        ),
        Decimal(0),
    ) == Decimal("22.21")

    def notice(months: int | None) -> Decimal:
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 27),
                employment=Employment(
                    ccnl_id=_ID,
                    level_code="6",
                    category=WorkerCategory.IMPIEGATO,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(
                        date(2025, 1, 1),
                        date(2026, 3, 31),
                        ended_by=TerminationCause.DISMISSAL,
                        just_cause=False,
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                    seniority=SeniorityFact.since(
                        date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
                    ),
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(
                    events=(
                        NoticeIndemnityEvent(
                            date(2026, 3, 31), conventional_seniority_months=months
                        ),
                    )
                ),
            )
        )
        assert any(d.capability == "termination_notice" for d in result.decisions), (
            result.decisions,
            result.issues,
        )
        return sum(
            (
                d.amount or Decimal(0)
                for d in result.decisions
                if d.capability == "termination_notice"
            ),
            Decimal(0),
        )

    # 1217.23 x 14 / 12 = 1420.10 per notice month; the credit adds one month.
    assert notice(None) == Decimal("1420.10")
    assert notice(12) == Decimal("2840.20")
