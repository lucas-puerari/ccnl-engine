"""Runs of a waiter paid by the percentage, where other rules read the basis.

Pubblici esercizi, level 4, 1,692.69 a month from June 2026.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    PollingDutyEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PaidHolidayDays,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNL = "pubblici-esercizi-fipe-angem"
_HIRED = date(2015, 6, 1)


def _input(
    month: int,
    received: int | None,
    *events: WorkEvent,
    holidays: int | None = 0,
    ended: date | None = None,
    role: str = "percentualista",
) -> PeriodInput:
    cause = None if ended is None else TerminationCause.RESIGNATION
    return PeriodInput(
        run=PayrollRun.regular(2026, month),
        payment_date=date(2026, month, 27),
        employment=Employment(
            ccnl_id=_CCNL,
            level_code="4",
            roles=frozenset({role}),
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED, ended, cause),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(
            events=events,
            service_percentage_pay=None if received is None else Decimal(received),
            paid_holiday_days=None if holidays is None else PaidHolidayDays(holidays),
        ),
    )


def _run(request: PeriodInput) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(request)


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def test_a_month_wholly_absent_owes_no_contribution() -> None:
    """No pay, no scatti and no minimum INPS base."""
    result = _run(_input(6, 0))

    assert result.period_gross == 0
    assert "inps_minimum_base_undetermined" not in _codes(result)
    assert "service_percentage_below_table" not in _codes(result)


def test_a_low_percentage_leaves_the_minimum_base_open() -> None:
    """The run does not know the days worked: 500.00 is below the minimum."""
    result = _run(_input(6, 500))

    assert {"inps_minimum_base_undetermined", "service_percentage_below_table"} <= (
        _codes(result)
    )


def test_the_part_month_pays_the_scatti_by_the_days() -> None:
    """Left on 15 June 2026: thirteen 26ths of two scatti of 33.05, 33.05."""
    result = _run(_input(6, 1000, ended=date(2026, 6, 15)))
    paid = {i.kind: i.amount for i in result.pay_items}

    assert paid["base_salary_earning"] == Decimal("1000.00")
    assert paid["seniority_earning"] == Decimal("33.05")


def test_the_holidays_not_stated_are_an_issue() -> None:
    """The day of each holiday is left out and said."""
    assert "paid_holiday_days_unknown" in _codes(_run(_input(6, 2000, holidays=None)))
    assert "paid_holiday_days_unknown" not in _codes(_run(_input(6, 2000)))


def test_a_holiday_on_a_sunday_is_counted_by_the_caller_alone() -> None:
    """1 November 2026 is a Sunday: one day, 65.10, and no second quota."""
    result = _run(_input(11, 2000, holidays=1))
    paid = [i.amount for i in result.pay_items if i.kind == "base_salary_earning"]

    assert paid == [Decimal("2065.10")]
    assert not [i for i in result.pay_items if "holiday" in i.item_id]


def test_the_leaves_of_an_event_have_no_balance() -> None:
    """Art. 141: five days paid 325.52, final, and nothing to settle."""
    taken = LeaveTakenEvent(
        date(2026, 6, 10), LeaveBucket.GIORNATE_PERMESSO, Decimal(5)
    )
    result = _run(_input(6, 2000, taken))
    (decision,) = [d for d in result.decisions if d.capability == "leave"]
    balances = {b.bucket for b in result.closing_state.accrual.leave.balances}

    assert decision.reason_code == "paid_in_monthly_pay"
    assert str(decision.status) == "final"
    assert LeaveBucket.GIORNATE_PERMESSO not in balances


def test_the_same_leave_of_another_worker_is_not_modelled() -> None:
    """The month's pay holds it: the CCNL keeps no balance of it."""
    taken = LeaveTakenEvent(
        date(2026, 6, 10), LeaveBucket.GIORNATE_PERMESSO, Decimal(5)
    )
    result = _run(_input(6, None, taken, role="other"))
    (decision,) = [d for d in result.decisions if d.capability == "leave"]

    assert decision.reason_code == "leave_bucket_not_modelled"


def test_the_ferie_taken_leave_the_balance() -> None:
    """A bucket the CCNL accrues is counted as for any worker."""
    taken = LeaveTakenEvent(date(2026, 6, 10), LeaveBucket.FERIE, Decimal(3))
    result = _run(_input(6, 2000, taken))
    (ferie,) = [
        b
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FERIE
    ]

    assert ferie.taken_twelfths == 36


def test_the_electoral_duty_is_paid_a_day_of_the_table() -> None:
    """Art. 141 with 140: a Sunday at the polls, two scatti included.

    (1,692.69 + 66.10) / 26 = 67.65.
    """
    duty = PollingDutyEvent((date(2026, 6, 14),), compensatory_rest=False)
    result = _run(_input(6, 2000, duty))

    assert [e.amount for e in result.ledger_entries if "_evt0" in e.entry_id] == [
        Decimal("67.65")
    ]


def test_the_decision_names_the_amount_received() -> None:
    """The base salary decision says how the month was paid."""
    result = _run(_input(6, 2000))
    (decision,) = [d for d in result.decisions if d.capability == "base_salary"]

    assert decision.reason_code == "pay_chain_paid_by_service_percentage"
    assert decision.inputs["service_percentage_pay"] == Decimal(2000)


def test_a_later_run_of_the_month_does_not_read_the_amount() -> None:
    """An extra-month run is paid on the table whatever the facts state."""
    request = replace(_input(6, None), run=PayrollRun.fourteenth(2026, 6))
    result = _run(request)

    assert "service_percentage_pay_unknown" not in _codes(result)
    assert result.period_gross == Decimal("1231.15")
