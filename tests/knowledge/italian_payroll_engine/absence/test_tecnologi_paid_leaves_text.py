"""Technologist paid leave: sequence Art. 2 p. 4 and 2008 Art. 31 p. 25.

2024 Arts. 95, 101 pp. 113, 119-120. Only the sequence fixes salary.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MedicalVisitEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def _run(*events: WorkEvent, week: int = 5) -> PeriodResult:
    hired = date(2022, 1, 1)  # Four years in band 0-5: EUR 2,878.15 in March 2026.
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="universita-tecnologi-aran",
                level_code="TECNOLOGO",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                full_time_week_days=week,
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


def test_four_suppressed_holiday_days() -> None:
    """2024 Art. 95(6) p. 113: 4 * (36/5) / 12 = 2.4 hours monthly.

    On six days 4 * 6 / 12 = 2 hours monthly, with no pay supplement.
    """
    for week, hours, ferie in (
        (5, Decimal("2.4"), Decimal(28)),
        (6, Decimal(2), Decimal(32)),
    ):
        regular = _run(week=week)
        taken = _run(
            LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.EX_FESTIVITA, Decimal(1)),
            week=week,
        )
        assert (
            regular.closing_state.accrual.leave.balance(
                LeaveBucket.EX_FESTIVITA, 2026
            ).accrued
            == hours
        )
        assert (
            regular.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026).accrued
            == ferie / 12
        )
        assert (
            gross_before_public_tfr(taken)
            == gross_before_public_tfr(regular)
            == Decimal("2878.15")
        )


def test_maternity_leave() -> None:
    """2008 Art. 31(2) p. 25: whole month preserves EUR 2,878.15."""
    regular = _run()
    leave = _run(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31)))
    assert (
        gross_before_public_tfr(leave) - leave.unpaid_absence_deduction
        == gross_before_public_tfr(regular)
        == Decimal("2878.15")
    )


def test_child_sickness() -> None:
    """2008 Art. 31(5) p. 25: first 30 days paid, 31st loses 2878.15/30 * 5 = 479.69."""

    def child(previous: int) -> AbsenceEvent:
        return AbsenceEvent(
            date(2026, 3, 2),
            Decimal(36),
            end_date=date(2026, 3, 6),
            working_days=5,
            no_pay_due=False,
            suspends_accrual=False,
            reason="child_sickness",
            child_born_on=date(2025, 6, 1),
            child_paid_days_before=previous,
        )

    regular = _run()
    paid = _run(child(25))
    unpaid = _run(child(30))
    assert (
        gross_before_public_tfr(paid) - paid.unpaid_absence_deduction
        == gross_before_public_tfr(regular)
        == Decimal("2878.15")
    )
    assert gross_before_public_tfr(unpaid) - unpaid.unpaid_absence_deduction == Decimal(
        "2398.46"
    )


def test_medical_visits() -> None:
    """2024 Art. 101 pp. 119-120: 18 hours, six hourly hours = a sick day.

    Daily visit: 2878.15/30 = 95.94 off and 95.94 back. Sequence
    has no standard accessory item; its first-ten-day cut is EUR 0.
    Two hourly hours keep all EUR 2,878.15; 12 prior + 2 <= 18.
    """
    daily = _run(
        MedicalVisitEvent(
            date(2026, 3, 2), used_hours=Decimal(12), daily_hours=Decimal(6)
        )
    )
    hourly = _run(MedicalVisitEvent(date(2026, 3, 2), Decimal(2), Decimal(12)))
    for result in (daily, hourly):
        assert gross_before_public_tfr(
            result
        ) - result.unpaid_absence_deduction == Decimal("2878.15")
        assert not any(i.code.startswith("medical_visit_hours_") for i in result.issues)
    assert sum(
        (i.amount for i in daily.pay_items if i.kind == "absence_deduction"), Decimal(0)
    ) == Decimal("95.94")
    assert sum(
        (i.amount for i in daily.pay_items if i.kind == "sickness_item"), Decimal(0)
    ) == Decimal("95.94")
    assert hourly.unpaid_absence_deduction == 0
