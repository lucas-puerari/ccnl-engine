"""The TFR and the notice indemnity are paid once across separate calls.

Metalmeccanico Federmeccanica C3, dismissed on 10 March 2026 without just
cause: the regular run of March settles the TFR and pays the indemnity of
the notice not given; its closing state names that run.  A later run on
that state stating either again is refused: an employment is settled once
and a termination has one notice (art. 2120 and 2118 c.c.).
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
from italian_payroll_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.interchange.state.services import stored_closing_state
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_ENGINE = PayrollEngine.bundled()
_HIRED, _ENDED = date(2016, 1, 1), date(2026, 3, 10)
_TFR = TerminationTFREvent(_ENDED, Decimal("20000.00"), Decimal("0.23"))
_NOTICE = NoticeIndemnityEvent(date(2026, 3, 2))
_MARCH = PayrollRunId(2026, 3, RunKind.REGULAR)


def _input(
    events: tuple[object, ...], state: PeriodState, kind: RunKind = RunKind.REGULAR
) -> PeriodInput:
    return PeriodInput(
        run=PayrollRun(run_kind=kind, month=3, year=2026),
        payment_date=date(2026, 3, 27)
        if kind is RunKind.REGULAR
        else date(2026, 3, 31),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            category=WorkerCategory.IMPIEGATO,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                _HIRED, _ENDED, TerminationCause.DISMISSAL, False
            ),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(events=events),  # type: ignore[arg-type]
        opening_state=state,
    )


def _march(events: tuple[object, ...]) -> PeriodResult:
    """Return the March run of ``events``.

    Returns:
        The result of March, on a new employment state.
    """
    return _ENGINE.calculate_period(_input(events, PeriodState.zero()))


def test_the_closing_state_names_the_run_that_paid() -> None:
    """March settled the TFR and paid the notice; the state says so."""
    termination = _march((_TFR, _NOTICE)).closing_state.termination

    assert (termination.tfr_settled_by, termination.notice_paid_by) == (
        _MARCH,
        _MARCH,
    )


def test_a_run_that_pays_neither_names_none() -> None:
    """Without the events nothing is settled."""
    termination = _march(()).closing_state.termination

    assert (termination.tfr_settled_by, termination.notice_paid_by) == (None, None)


@pytest.mark.parametrize(
    ("event", "paid"),
    [(_TFR, "settled the TFR"), (_NOTICE, "paid the notice indemnity")],
)
def test_a_later_run_stating_it_again_is_refused(event: object, paid: str) -> None:
    """The adjustment run of March on the closed state, even after a reload."""
    stored = stored_state_to_json(stored_closing_state(_march((_TFR, _NOTICE))))
    state = stored_state_from_json(stored).state

    with pytest.raises(InvalidInputError, match=paid):
        _ENGINE.calculate_period(_input((event,), state, RunKind.ADJUSTMENT))


def test_a_later_run_without_them_is_accepted() -> None:
    """The adjustment run of March stating neither runs on the closed state."""
    state = _march((_TFR, _NOTICE)).closing_state

    result = _ENGINE.calculate_period(_input((), state, RunKind.ADJUSTMENT))

    assert result.closing_state.termination == state.termination
