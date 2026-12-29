"""The extraordinary leave, paid by INPS on the last pay up to a yearly maximum.

Metalmeccanico Federmeccanica C3 impiegato, 2158.26 EUR a month, 13 monthly
payments a year.  By hand (art. 42 c. 5-ter D.Lgs. 151/2001):

- the whole of March 2026, last pay 2158.26: 2158.26 * 13 / 365 =
  76.869534 a day, below the 2026 maximum of 119.14, for 31 days = 2382.96;
  the whole monthly pay 2158.26 is deducted;
- last pay 4000.00: 142.47 a day, capped at 119.14, 31 days = 3693.34;
- a year the bundle does not list is paid uncapped: 4416.44;
- a leap year divides by 366 (INPS circ. 64/2001 par. 4): 4000.00 * 13 /
  366 = 142.076503 a day, for the 29 days of February 2028 = 4120.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.absence.insured.extraordinary.handlers import _indemnity
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import ExtraordinaryLeaveEvent, WorkEvent
from italian_payroll_engine.extra_month.qualification.services import non_accruing_days
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.pay_item.facade import AbsenceDeduction, MaternityItem
from tests.integration.italian_payroll_engine.year.builders import NextYearRepository

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 1)


def _run(
    *events: WorkEvent, year: int = 2026, pattern: WorkPattern | None = None
) -> PeriodResult:
    """Return March of ``year`` with ``events``, on ``pattern`` when given.

    Returns:
        The result of the run.
    """
    engine = (
        PayrollEngine.bundled()
        if year == 2026
        else PayrollEngine(repository=NextYearRepository())
    )
    return engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=date(year, 3, 27),
            employment=Employment(
                ccnl_id="metalmeccanico-federmeccanica",
                level_code="C3",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=None if pattern is None else WeeklyHours(Decimal(24)),
                work_pattern=pattern,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _march(last_pay: Decimal | None, year: int = 2026) -> ExtraordinaryLeaveEvent:
    return ExtraordinaryLeaveEvent(date(year, 3, 1), date(year, 3, 31), last_pay)


def _amounts(result: PeriodResult) -> dict[str, tuple[Decimal, Decimal]]:
    return {
        i.kind: (i.amount, i.absence_days)
        for i in result.pay_items
        if isinstance(i, AbsenceDeduction | MaternityItem)
    }


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def test_a_whole_month_on_the_last_pay() -> None:
    """31 days at 13 monthly payments over 365, the month deducted."""
    result = _run(_march(Decimal("2158.26")))

    assert _amounts(result) == {
        "absence_deduction": (Decimal("2158.26"), Decimal(26)),
        "maternity_item": (Decimal("2382.96"), Decimal(31)),
    }
    assert {i.item_id.rsplit("_", 1)[-1] for i in result.pay_items} >= {"abs", "inps"}
    (decision,) = (d for d in result.decisions if d.capability == "extraordinary_leave")
    assert (decision.amount, decision.status) == (Decimal("2382.96"), "final")
    assert "extraordinary_paid_days_unknown" not in _codes(result)
    assert "inps_minimum_base_undetermined" not in _codes(result)


def test_a_vertical_part_time_without_its_paid_days_is_provisional() -> None:
    """Its pay over its paid days, which the request does not state."""
    days = (Decimal(8), Decimal(8), Decimal(8), *(Decimal(0),) * 4)
    result = _run(_march(Decimal(1300)), pattern=WorkPattern(weekday_hours=days))
    (issue,) = (i for i in result.issues if i.code == "extraordinary_paid_days_unknown")
    (decision,) = (d for d in result.decisions if d.capability == "extraordinary_leave")

    assert (issue.fact, issue.status) == ("last_month_paid_days", "provisional")
    assert decision.status == "provisional"


def test_a_vertical_part_time_divides_its_pay_by_the_paid_days() -> None:
    """INPS circ. 64/2001 par. 4: 'divisa per il numero dei giorni retribuiti'.

    1300.00 * 13 / 12 over 13 paid days: 108.333333 a day, below the 2026
    maximum, for the 31 days of March = 3358.33, with no issue on the days.
    """
    days = (Decimal(8), Decimal(8), Decimal(8), *(Decimal(0),) * 4)
    leave = ExtraordinaryLeaveEvent(
        date(2026, 3, 1), date(2026, 3, 31), Decimal(1300), last_month_paid_days=13
    )
    result = _run(leave, pattern=WorkPattern(weekday_hours=days))

    assert _amounts(result)["maternity_item"] == (Decimal("3358.33"), Decimal(31))
    assert "extraordinary_paid_days_unknown" not in _codes(result)


def test_a_horizontal_part_time_needs_no_paid_days() -> None:
    """Hours on the five days of the week: its last pay over the 365 days."""
    days = (*(Decimal("4.8"),) * 5, *(Decimal(0),) * 2)
    result = _run(_march(Decimal(1300)), pattern=WorkPattern(weekday_hours=days))

    assert "extraordinary_paid_days_unknown" not in _codes(result)
    # 1,300.00 x 13 / 365 x 31.
    assert _amounts(result)["maternity_item"] == (Decimal("1435.34"), Decimal(31))


def test_a_leap_year_divides_by_366() -> None:
    """February 2028: 29 days of 4000.00 * 13 / 366, no 2028 maximum listed."""
    rates = load_insured_absence_rates().extraordinary_leave

    amount, unknown = _indemnity(
        date(2028, 2, 1), date(2028, 2, 29), Decimal(4000) * 13, rates
    )

    assert (amount, unknown) == (Decimal("4120.22"), {2028})


def test_the_daily_maximum_of_the_year_caps_the_indemnity() -> None:
    """2026: 119.14 a day."""
    result = _run(_march(Decimal(4000)))

    assert _amounts(result)["maternity_item"] == (Decimal("3693.34"), Decimal(31))
    assert "extraordinary_leave_ceiling_unknown" not in _codes(result)


def test_a_year_without_a_maximum_is_paid_uncapped() -> None:
    """The bundle lists no maximum of 2027: the run says so."""
    result = _run(_march(Decimal(4000), 2027), year=2027)

    assert _amounts(result)["maternity_item"] == (Decimal("4416.44"), Decimal(31))
    (issue,) = (
        i for i in result.issues if i.code == "extraordinary_leave_ceiling_unknown"
    )
    assert (issue.status, "for 2027:" in issue.message) == ("provisional", True)
    (decision,) = (d for d in result.decisions if d.capability == "extraordinary_leave")
    assert (decision.status, decision.reason_code) == (
        "provisional",
        "extraordinary_leave_ceiling_unknown",
    )


def test_without_the_last_pay_a_fact_is_missing() -> None:
    """The run takes its own monthly pay meanwhile."""
    result = _run(_march(None))

    (issue,) = (i for i in result.issues if i.fact == "last_fixed_pay")
    assert (issue.code, issue.capability) == (
        "extraordinary_last_pay_unknown",
        "extraordinary_leave",
    )
    assert _amounts(result)["maternity_item"] == (Decimal("2382.96"), Decimal(31))


def test_the_leave_accrues_no_13th_no_leave_and_no_tfr() -> None:
    """Art. 42 c. 5-quinquies."""
    leave = _march(Decimal("2158.26"))
    worked, away = _run(), _run(leave)

    assert non_accruing_days((leave,)) == frozenset(
        date(2026, 3, day) for day in range(1, 32)
    )
    assert away.closing_state.accrual.leave != worked.closing_state.accrual.leave
    (tfr,) = (d.amount for d in away.decisions if d.capability == "tfr")
    assert tfr == Decimal(0)
