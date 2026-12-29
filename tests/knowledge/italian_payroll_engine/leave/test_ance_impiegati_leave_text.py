"""Edilizia ANCE, impiegati: ferie, permits, study hours, dues and scatti.

Testo coordinato of the CCNL of 21 February 2025 (PDF pp. 42-50, 55 and 77).

- Art. 62: "quattro settimane di calendario", five working days a week or six;
  a twelfth a month.
- Art. 43-bis: "un'ora ogni 20 ore di lavoro ordinario effettivamente prestato
  fino ad un massimo di 88 ore annue", not to be taken "oltre il 30 giugno
  dell'anno successivo"; the hours left are paid.
- Art. 44, last comma: an hour is the monthly pay "per centosettantatre".

Level 6 from March 2026: 2,011.23 + 529.63 + 10.33 = 2,551.19 a month.  Hired on
1 January and ended on 31 May, nothing taken:

- 20 x 5/12 = 8.33 days at 2,551.19 x 8 / 173 = 983.12; on six days 10 days at
  2,551.19 / 25.95, the same 983.12;
- 88 x 5/12 = 36.67 hours at 2,551.19 / 173 = 540.71, element by element;
- ten hours of 2025 left in June 2026 are 147.47.

Art. 49: an "Imp. 4ª" has 8.22 for each biennio.  Art. 90 B: "150 ore in un
triennio".  Art. 75: the delegation has an "importo definito".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import LeaveBucket, StudyPermitEvent, StudyPermitKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("edilizia-ance-impiegati")

_HIRED = date(2026, 1, 1)
_END = date(2026, 5, 31)


def _run(
    month: int,
    *events: WorkEvent,
    period: EmploymentPeriod,
    left: tuple[LeaveBalance, ...] = (),
    level: str = "6",
    days: int = 5,
    part_time: bool = False,
    dues: str | None = None,
) -> PeriodResult:
    full, half = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati",
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(
                    period.started_on, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                full_time_week_days=days,
                weekly_hours=half if part_time else None,
                full_time_weekly_hours=full if part_time else None,
                union_dues_from=date(2026, month, 1) if dues else None,
                union_dues_amount=Decimal(dues) if dues else None,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
            opening_state=(
                fresh_tax_year(2026, leave_balances=left)
                if left
                else PeriodState.zero()
            ),
        )
    )


def _leave(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.split("_")[1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


def _four_months(ferie: int, rol: int) -> tuple[LeaveBalance, ...]:
    """Return the leave of January to April, none taken, in twelfths.

    Returns:
        Four times the yearly days and hours.
    """
    return (
        LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(4 * ferie), Decimal(0)),
        LeaveBalance(LeaveBucket.ROL, 2026, Decimal(4 * rol), Decimal(0)),
    )


@pytest.mark.parametrize(
    ("days", "ferie"), [(5, 20), (6, 24)], ids=["five-days", "six-days"]
)
def test_the_ferie_left_at_the_end(days: int, ferie: int) -> None:
    """Five twelfths of four weeks are worth the same on both weeks."""
    result = _run(
        5,
        period=EmploymentPeriod(_HIRED, _END),
        left=_four_months(ferie, 88),
        days=days,
    )

    assert _leave(result)["ferie"] == Decimal("983.12")


def test_the_permits_left_at_the_end() -> None:
    """Five twelfths of 88 hours."""
    result = _run(5, period=EmploymentPeriod(_HIRED, _END), left=_four_months(20, 88))

    assert _leave(result)["rol"] == Decimal("540.71")


def test_the_leave_left_is_out_of_the_tfr() -> None:
    """Art. 72 lists its pay "esclusivamente": the quota falls by the 0.50%.

    Four of the five twelfths of 983.12 and 540.71 are 1,219.06, in the INPS
    base alone: 6.10.
    """
    period = EmploymentPeriod(_HIRED, _END)
    none, left = (
        sum(
            (e.amount for e in run.ledger_entries if e.account == "tfr_accrual"),
            Decimal(0),
        )
        for run in (
            _run(5, period=period, left=_four_months(0, 0)),
            _run(5, period=period, left=_four_months(20, 88)),
        )
    )

    assert none - left == Decimal("6.10")


def test_a_part_time_worker_has_half_the_pay_of_a_day() -> None:
    """Twenty hours of forty: the same days at half the pay, half the hours."""
    result = _run(
        5,
        period=EmploymentPeriod(_HIRED, _END),
        left=_four_months(20, 44),
        part_time=True,
    )

    assert _leave(result) == {"ferie": Decimal("491.56"), "rol": Decimal("270.36")}


def test_the_permits_of_the_year_before_are_paid_in_june() -> None:
    """Ten hours of 2025: nothing in May, 147.47 in June."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    left = (LeaveBalance(LeaveBucket.ROL, 2025, Decimal(120), Decimal(0)),)

    assert _leave(_run(5, period=period, left=left)) == {}
    assert _leave(_run(6, period=period, left=left)) == {"rol": Decimal("147.47")}


def test_the_hours_of_study_are_150() -> None:
    """The hour that makes 150 keeps the pay; one more is refused."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    kind, day = StudyPermitKind.RIGHT_TO_STUDY, date(2026, 6, 8)
    whole = StudyPermitEvent(day, kind, Decimal(8), Decimal(142))

    assert _run(6, whole, period=period).period_net == _run(6, period=period).period_net
    with pytest.raises(InvalidInputError):
        _run(6, StudyPermitEvent(day, kind, Decimal(1), Decimal(150)), period=period)


def test_the_dues_of_a_delegation() -> None:
    """20.00 a month signed by the worker come off the net alone."""
    period = EmploymentPeriod(date(2025, 1, 1), None)
    plain, delegated = _run(6, period=period), _run(6, period=period, dues="20.00")

    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal("20.00")


@pytest.mark.parametrize(
    ("level", "five"),
    [
        ("1", "41.10"),
        ("2", "41.10"),
        ("3", "44.95"),
        ("4", "48.10"),
        ("5", "52.30"),
        ("6", "64.25"),
        ("7", "69.70"),
    ],
    ids=["1", "2", "3", "4", "5", "6", "7"],
)
def test_the_scatti_of_art_49(level: str, five: str) -> None:
    """Hired in 2010: the five scatti, 8.22 each at levels 1 and 2."""
    result = _run(3, period=EmploymentPeriod(date(2010, 1, 1), None), level=level)

    assert [i.amount for i in result.pay_items if i.kind == "seniority_earning"] == [
        Decimal(five)
    ]
