"""Area Sanità Art. 9: leave on five and six days, in credited twelfths."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.leave.types import LeaveBucket

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"


def _march(
    agreement: str,
    employment: EmploymentPeriod,
    *,
    week: int = 5,
    public_since: date | None = None,
    pattern: tuple[Decimal, ...] | None = None,
    term: date | None = None,
) -> PeriodResult:
    """Use an empty opening leave balance and state any recognised service.

    Returns:
        The result of that March payroll run.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id=agreement,
                level_code="DIRIGENTE",
                employment_period=employment,
                contract_type=Permanent()
                if term is None
                else FixedTerm(term_ends_on=term),
                pension_fund=NoPensionFund(),
                seniority=SeniorityFact.since(
                    public_since or employment.started_on,
                    SenioritySource.EMPLOYER_RECORDS,
                ),
                full_time_week_days=week,
                full_time_weekly_hours=WeeklyHours(Decimal(38)),
                weekly_hours=WeeklyHours(
                    sum(pattern, Decimal(0)) if pattern else Decimal(38)
                ),
                work_pattern=WorkPattern(weekday_hours=pattern) if pattern else None,
            ),
            employer=EmployerProfile(Headcount(500)),
        )
    )


def _accrued(result: PeriodResult) -> Decimal:
    """Read the March closing balance.

    Returns:
        Accrued leave in working days.
    """
    return result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026).accrued


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("week", "months", "days"),
    [(5, 35, 26), (5, 36, 28), (6, 35, 30), (6, 36, 32)],
)
def test_entry_and_established_leave(
    agreement: str, week: int, months: int, days: int
) -> None:
    """A complete March earns 26, 28, 30 or 32 working days divided by twelve."""
    started = date(2026, 3, 1)
    prior_public = date(2023, 3 if months == 36 else 4, 1)
    assert (
        _accrued(
            _march(
                agreement,
                EmploymentPeriod(started, None),
                week=week,
                public_since=prior_public,
            )
        )
        == Decimal(days) / 12
    )


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(("start", "days"), [(16, 26), (17, 0)])
def test_first_fixed_term_month(agreement: str, start: int, days: int) -> None:
    """Sixteen calendar days credit 26/12; at fifteen days no credit is due."""
    result = _march(
        agreement, EmploymentPeriod(date(2026, 3, start), None), term=date(2026, 5, 31)
    )
    assert _accrued(result) == Decimal(days) / 12


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("pattern", "annual"),
    [
        (("7.6", "7.6", "7.6", "0", "0", "0", "0"), "16.8"),
        (("4.56", "4.56", "4.56", "4.56", "4.56", "0", "0"), "28"),
    ],
    ids=["vertical", "horizontal"],
)
def test_only_vertical_part_time_reduces_days(
    agreement: str, pattern: tuple[str, ...], annual: str
) -> None:
    """The same 22.8 weekly hours yield 28 x 3/5/12 vs. 28/12."""
    result = _march(
        agreement,
        EmploymentPeriod(date(2020, 1, 1), None),
        pattern=tuple(map(Decimal, pattern)),
    )
    assert _accrued(result) == Decimal(annual) / 12


@pytest.mark.parametrize(
    ("agreement", "expected"), [(_MEDICAL, "404.94"), (_HEALTH, "348.01")]
)
@pytest.mark.parametrize("eligible", [False, True])
def test_only_eligible_leave_is_cashed_out_at_exit(
    agreement: str, expected: str, eligible: bool
) -> None:
    """Earn 26/12 days in March and price each at monthly pay / 26.

    Medical: 4,859.33 / 12 = 404.94. Other health: 4,176.12 / 12 = 348.01.
    No cashout when the statutory and service conditions are not certified.
    """
    employment = EmploymentPeriod(
        date(2026, 3, 1),
        date(2026, 3, 31),
        ended_by=TerminationCause.RESIGNATION,
        leave_cashout_eligible=eligible,
    )
    paid = sum(
        item.amount
        for item in _march(agreement, employment).pay_items
        if item.item_id.startswith("leave_ferie_")
    )
    assert paid == (Decimal(expected) if eligible else Decimal(0))
