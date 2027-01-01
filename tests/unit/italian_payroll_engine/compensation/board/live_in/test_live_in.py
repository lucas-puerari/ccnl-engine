"""The board of a live-in worker, valued on the pay by Commercio art. 233.

Art. 233 (2026 text, PDF p. 237): without local rules, board and lodging
are worth half of the retribuzione di fatto of art. 212, board of two meals
a third, of one meal a quarter, lodging a fifth.  A level 4 of March 2026
with the terzo elemento (no provincial element): 1,257.46 + 524.22 + 2.07
= 1,783.75 a month.  Paid by the worker, the value comes off the net pay;
free, it enters the TFR base (art. 253, PDF p. 247).  No tax or INPS base
moves.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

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
from italian_payroll_engine.compensation.board.live_in.models import LiveInBoardShares
from italian_payroll_engine.compensation.board.live_in.rules import (
    free_board_value,
)
from italian_payroll_engine.compensation.board.live_in.validators import live_in_errors
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    BoardTakenEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 1)
_HIRED = date(2026, 1, 1)
_EMPLOYMENT = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(_HIRED, None),
    seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
    pension_fund=NoPensionFund(),
    roles=frozenset(),
)


def _run(*events: object, employment: Employment = _EMPLOYMENT) -> PeriodResult:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=EmployerProfile(
                headcount=Headcount(20), provincial_pay_element=False
            ),
            facts=PeriodFacts(events=events),  # type: ignore[arg-type]
        )
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.parametrize("second", ["lodging", "one_meal"])
def test_a_run_values_one_live_in_board(second: str) -> None:
    """Each event is worth the whole month: a second one would count twice."""
    first = BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=True)
    other = BoardTakenEvent(_DAY, live_in=second, live_in_charged=True)
    with pytest.raises(InvalidInputError, match=rf"^.*\(lodging, {second}\)"):
        _run(first, other)


@pytest.mark.parametrize("count", [0, 1, 2, 3])
def test_only_live_in_events_count_towards_the_limit(count: int) -> None:
    """One monthly valuation is allowed beside counted or unrelated events."""
    kinds = ("two_meals", "board_and_lodging", "one_meal")[:count]
    boards = tuple(BoardTakenEvent(_DAY, live_in=kind) for kind in kinds)
    events = (
        BoardTakenEvent(_DAY, meals=2),
        SimpleNamespace(live_in="unrelated"),
        *boards,
    )
    errors = live_in_errors(event for event in events)
    if count < 2:
        assert errors == ()
    else:
        (reason,) = errors
        assert reason.split()[0] == str(count)
        assert reason.partition("(")[2].partition(")")[0].split(", ") == list(kinds)


def _series(value: str | None) -> dict[str, object]:
    period: dict[str, object] = {"valid_from": "2024-04-01", "valid_until": None}
    period.update({"value": value} if value else {"gap_kind": "missing"})
    return {"periods": [period]}


@pytest.mark.parametrize("divisor", ["0", "-2"])
def test_a_divisor_must_be_above_zero(divisor: str) -> None:
    """A share of the pay is a divisor above zero."""
    with pytest.raises(ValueError, match="not above zero"):
        LiveInBoardShares.model_validate({
            "board_and_lodging": _series("2"),
            "two_meals": _series("3"),
            "one_meal": _series("4"),
            "lodging": _series(divisor),
        })


def test_a_gap_period_holds_no_divisor() -> None:
    """A gap period carries no value: the model accepts it."""
    shares = LiveInBoardShares.model_validate({
        "board_and_lodging": _series(None),
        "two_meals": _series("3"),
        "one_meal": _series("4"),
        "lodging": _series("5"),
    })

    assert shares.board_and_lodging.periods[0].value is None


def test_the_value_of_the_free_boards() -> None:
    """Counted meals and other events add nothing; two boards add up."""
    terms = HourlyTerms()
    lodging = BoardTakenEvent(
        _DAY, live_in="lodging", live_in_charged=False, live_in_value=Decimal(150)
    )
    meals = BoardTakenEvent(_DAY, meals=2, meal_price=Decimal(5))

    excluded = free_board_value((meals, "other"), terms)
    assert excluded == Decimal(0)
    assert isinstance(excluded, Decimal)
    assert free_board_value((meals, lodging, lodging), terms) == 300
