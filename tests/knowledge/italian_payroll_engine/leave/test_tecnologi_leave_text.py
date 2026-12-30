"""Technologist leave: sequence Art. 2, PDF p. 4; 2024 Art. 95, pp. 113-115.

The sequence alone fixes pay: EUR 2,878.15 per month from 1 March 2026.
The 2024 university leave provisions govern legal entitlement, not salary.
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
from italian_payroll_engine.events import LeaveTakenEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
    WorkPattern,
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


def _run(
    hired: date,
    week: int = 5,
    *,
    eligible: bool | None = None,
    end: bool = False,
    events: tuple[WorkEvent, ...] = (),
    pattern: WorkPattern | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="universita-tecnologi-aran",
                level_code="TECNOLOGO",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    date(2026, 3, 31) if end else None,
                    ended_by=TerminationCause.RESIGNATION if end else None,
                    leave_cashout_eligible=eligible,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                full_time_week_days=week,
                work_pattern=pattern,
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=events),
        )
    )


@pytest.mark.parametrize(
    ("hired", "week", "days"),
    [
        (date(2020, 1, 1), 6, 32),
        (date(2026, 1, 1), 6, 30),
        (date(2020, 1, 1), 5, 28),
        (date(2026, 1, 1), 5, 26),
    ],
)
def test_six_and_five_day_entitlements(hired: date, week: int, days: int) -> None:
    """Art. 95(2-5): monthly credits are 32/12, 30/12, 28/12 and 26/12."""
    result = _run(hired, week)
    balance = result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
    assert balance.accrued == Decimal(days) / 12
    assert not any(
        str(item.item_id).startswith("leave_ferie_") for item in result.pay_items
    )


def test_certified_termination_cashout() -> None:
    """Art. 95(9,15), declaration 7: 2878.15 * 26 / 12 / 30 = EUR 207.87.

    Monthly salary divided by thirty is a derived valuation, not a quoted rate.
    Certification is a caller fact; neither resignation nor unused days suffice.
    """
    for eligible, expected in (
        (None, Decimal(0)),
        (False, Decimal(0)),
        (True, Decimal("207.87")),
    ):
        result = _run(date(2026, 3, 1), eligible=eligible, end=True)
        paid = sum(
            (
                item.amount
                for item in result.pay_items
                if str(item.item_id).startswith("leave_ferie_")
            ),
            Decimal(0),
        )
        assert paid == expected
        assert any(
            issue.code == "leave_cashout_eligibility_not_declared"
            for issue in result.issues
        ) == (eligible is not True)


def test_paid_leave_preserves_sequence_salary() -> None:
    """2024 Art. 95(1), p. 113: one paid day leaves EUR 2,878.15 intact."""
    hired = date(2022, 1, 1)
    ordinary = _run(hired)
    taken = _run(
        hired,
        events=(LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.FERIE, Decimal(1)),),
    )
    assert gross_before_public_tfr(ordinary) == Decimal("2878.15")
    assert gross_before_public_tfr(taken) == gross_before_public_tfr(ordinary)
    assert taken.closing_state.accrual.leave.balance(
        LeaveBucket.FERIE, 2026
    ).taken == Decimal(1)


def test_sickness_preserves_leave_accrual() -> None:
    """2024 Art. 95(14), p. 114: five sick days do not reduce 28/12."""
    result = _run(
        date(2020, 1, 1),
        events=(SicknessEpisode("sick", date(2026, 3, 2), date(2026, 3, 6)),),
    )
    assert (
        result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026).accrued
        == Decimal(28) / 12
    )


def test_fifteen_day_boundary() -> None:
    """2024 Art. 95(7), p. 113: March 16-31 = 16 days, 17-31 = 15."""
    assert (
        _run(date(2026, 3, 16))
        .closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
        .accrued
        == Decimal(26) / 12
    )
    assert (
        _run(date(2026, 3, 17))
        .closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
        .accrued
        == 0
    )


def test_vertical_week_leave() -> None:
    """2024 Art. 109(9), p. 133: 28 days * 3 / 5 / 12 = 1.4 days."""
    pattern = WorkPattern(
        weekday_hours=(
            Decimal(8),
            Decimal(8),
            Decimal(8),
            Decimal(0),
            Decimal(0),
            Decimal(0),
            Decimal(0),
        )
    )
    result = _run(date(2020, 1, 1), pattern=pattern)
    assert result.closing_state.accrual.leave.balance(
        LeaveBucket.FERIE, 2026
    ).accrued == Decimal("1.4")
