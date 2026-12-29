"""Confimi art. 68: the days without work suspend the notice.

"le giornate di mancata prestazione determinano la sospensione del periodo
di preavviso."
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2023, 1, 1)
_ENDED = date(2026, 4, 16)


def _unworked(
    state: PeriodState, absences: tuple[AbsenceEvent, ...] = ()
) -> tuple[str, str]:
    """Level 5, dismissed on 1 March: 1 1/2 months, from 2 March to 16 April.

    Returns:
        The days of notice left unworked and the monthly pays of the band.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 30),
            employment=Employment(
                ccnl_id="metalmeccanico-confimi-pmi",
                level_code="5",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, _ENDED, TerminationCause.DISMISSAL, just_cause=False
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=state,
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(date(2026, 3, 1)), *absences)
            ),
        )
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_notice" and "unworked_days" in d.inputs
    )
    return str(decision.inputs["unworked_days"]), str(
        decision.inputs["indemnity_months"]
    )


def test_a_notice_without_absences_is_worked() -> None:
    """The employment lasts the whole notice."""
    assert _unworked(PeriodState.zero()) == ("0", "1.5")


def test_the_ferie_suspend_it() -> None:
    """Five days of ferie in March push the end five days on."""
    zero = PeriodState.zero()
    state = replace(
        zero,
        accrual=replace(
            zero.accrual, ferie_spans=((date(2026, 3, 16), date(2026, 3, 20)),)
        ),
    )

    assert _unworked(state)[0] == "5"


def test_an_unpaid_absence_suspends_it() -> None:
    """Three unpaid days of April push the end three days on."""
    absence = AbsenceEvent(
        date(2026, 4, 7),
        Decimal(24),
        hourly_rate=Decimal("12.50"),
        end_date=date(2026, 4, 9),
        suspends_accrual=False,
        no_pay_due=True,
    )

    assert _unworked(PeriodState.zero(), (absence,))[0] == "3"
