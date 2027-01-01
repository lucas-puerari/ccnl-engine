"""The absences that suspend a notice, and the causes they suspend it for.

AGIDAE art. 87 c. 2: "La sopravvenuta malattia interrompe il preavviso":
sickness alone, not the work injury.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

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
from italian_payroll_engine.employment.period.causes.types import DismissalGround
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("scuole-private-agidae")


_CCNL = "scuole-private-agidae"
_HIRED = date(2023, 1, 1)
_SPAN = (date(2026, 3, 20), date(2026, 3, 24))


def _unworked(state: PeriodState, ground: DismissalGround | None = None) -> str:
    """April 2026: L2, dismissed on 15 March, the employment ending on 15 April.

    Returns:
        The days of notice left unworked.
    """
    ended = date(2026, 4, 15)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 30),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="L2",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    ended,
                    ended_by=TerminationCause.DISMISSAL,
                    just_cause=False,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=state,
            facts=PeriodFacts(events=(NoticeIndemnityEvent(date(2026, 3, 15)),)),
        )
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_notice" and "unworked_days" in d.inputs
    )
    return str(decision.inputs["unworked_days"])


def test_a_sickness_moves_the_notice() -> None:
    """One month from 16 March ends on 15 April; five sick days push it on."""
    zero = PeriodState.zero()
    sick = replace(
        zero,
        accrual=replace(
            zero.accrual, sickness_episodes=(SicknessEpisode("s", *_SPAN),)
        ),
    )

    assert (_unworked(zero), _unworked(sick)) == ("0", "5")


def test_a_work_injury_does_not() -> None:
    """Art. 87 names sickness alone."""
    zero = PeriodState.zero()
    injured = replace(zero, accrual=replace(zero.accrual, injury_spans=(_SPAN,)))

    assert _unworked(injured) == "0"


def test_the_closure_of_the_school_brings_four_months() -> None:
    """Art. 87 c. 3: 4 months on the total closure, to 15 July."""
    assert _unworked(PeriodState.zero(), DismissalGround.CLOSURE) == "91"
