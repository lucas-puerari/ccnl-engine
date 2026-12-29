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

from dataclasses import replace
from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.board.live_in.models import LiveInBoardShares
from italian_payroll_engine.compensation.board.live_in.rules import (
    CHARGE_UNSTATED,
    LOCAL_RULE_UNSTATED,
    LODGING_FRINGE,
    free_board_value,
    live_in_value,
)
from italian_payroll_engine.compensation.board.price.handlers import (
    BOARD_PRICE,
    LIVE_IN_TFR,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    DecisionOrigin,
    IssueCause,
)
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    BoardTakenEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_DAY = date(2026, 3, 1)
_HIRED = date(2026, 1, 1)
_PAY = Decimal("1783.75")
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


def _decisions(result: PeriodResult) -> list[CalculationDecision]:
    return [
        d
        for d in result.decisions
        if d.capability == "board_price"
        and d.origin is not DecisionOrigin.CALLER_SUPPLIED
    ]


def _board(result: PeriodResult) -> tuple[str, Decimal | None]:
    (decision,) = _decisions(result)
    return decision.reason_code, decision.amount


def _tfr(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def _issue(result: PeriodResult, code: str) -> CalculationIssue:
    (issue,) = [i for i in result.issues if i.code == code]
    return issue


@pytest.mark.census("commercio-confcommercio")
def test_free_board_and_lodging_is_half_the_pay_in_the_tfr_base() -> None:
    """1,783.75 / 2 = 891.88 (a: not 1/3 + 1/5 = 951.33), in the TFR only.

    The quota is rounded on each base: (1,783.75 + 891.88) / 13.5 = 198.19
    against 1,783.75 / 13.5 = 132.13, less the same 0.50% IVS.
    """
    plain = _run()
    board = _run(
        BoardTakenEvent(_DAY, live_in="board_and_lodging", live_in_charged=False)
    )

    assert _board(board) == (LIVE_IN_TFR, Decimal("891.88"))
    assert _tfr(board) - _tfr(plain) == Decimal("198.19") - Decimal("132.13")
    assert board.period_gross == plain.period_gross == _PAY
    assert board.period_net == plain.period_net
    assert board.contribution_breakdown == plain.contribution_breakdown
    assert board.tax_computation == plain.tax_computation
    assert {LOCAL_RULE_UNSTATED, LODGING_FRINGE} <= _codes(board)


@pytest.mark.census("commercio-confcommercio")
def test_board_the_worker_pays_comes_off_the_net_only() -> None:
    """Two meals a day: 1,783.75 / 3 = 594.58, withheld; TFR unchanged."""
    plain = _run()
    board = _run(BoardTakenEvent(_DAY, live_in="two_meals", live_in_charged=True))

    assert _board(board) == (BOARD_PRICE, Decimal("594.58"))
    assert board.period_net == plain.period_net - Decimal("594.58")
    assert _tfr(board) == _tfr(plain)
    assert board.contribution_breakdown == plain.contribution_breakdown
    assert board.tax_computation == plain.tax_computation
    assert LODGING_FRINGE not in _codes(board)


@pytest.mark.census("commercio-confcommercio")
def test_the_pay_counts_seniority_allowances_and_individual_elements() -> None:
    """A cassiere of 2020 with a superminimo of 100.00, one meal a day.

    1,783.75 + 2 scatti x 20.66 + indennità di cassa 62.87 (from November
    2025) + 100.00 = 1,987.94; a quarter, 496.985, is 496.99.
    """
    hired = date(2020, 3, 1)
    cassiere = replace(
        _EMPLOYMENT,
        employment_period=EmploymentPeriod(hired, None),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        roles=frozenset({"cassiere"}),
        individual_elements=(IndividualElement("superminimo", Decimal("100.00")),),
    )
    board = _run(
        BoardTakenEvent(_DAY, live_in="one_meal", live_in_charged=False),
        employment=cassiere,
    )

    assert board.period_gross == Decimal("1987.94")
    assert _board(board) == (LIVE_IN_TFR, Decimal("496.99"))


@pytest.mark.census("commercio-confcommercio")
def test_a_part_timer_values_the_lodging_on_the_part_time_pay() -> None:
    """20 of 40 hours: 891.88 a month (half of 1,783.75), a fifth 178.38."""
    part_time = replace(
        _EMPLOYMENT,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    board = _run(
        BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=False),
        employment=part_time,
    )

    assert board.period_gross == Decimal("891.88")
    assert _board(board) == (LIVE_IN_TFR, Decimal("178.38"))
    assert LODGING_FRINGE in _codes(board)


def test_overtime_stays_out_of_the_pay() -> None:
    """Art. 212 leaves overtime out: the half is 891.88 with it too."""
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(4), kind=OvertimeKind.WEEKDAY)
    board = _run(
        overtime,
        BoardTakenEvent(_DAY, live_in="board_and_lodging", live_in_charged=True),
    )

    assert board.period_gross > _PAY
    assert _board(board) == (BOARD_PRICE, Decimal("891.88"))


@pytest.mark.census("commercio-confcommercio")
def test_a_local_value_stands_in_for_the_share() -> None:
    """A provincial rule of 1973 values the lodging at 150.00: no notice."""
    board = _run(
        BoardTakenEvent(
            _DAY,
            live_in="lodging",
            live_in_charged=True,
            live_in_value=Decimal("150.00"),
        )
    )

    assert _board(board) == (BOARD_PRICE, Decimal("150.00"))
    assert LOCAL_RULE_UNSTATED not in _codes(board)
    assert "less what the worker pays" in _issue(board, LODGING_FRINGE).message
    (decision,) = _decisions(board)
    assert decision.inputs == {"live_in": "lodging", "stated_value": Decimal("150.00")}


@pytest.mark.parametrize("second", ["lodging", "one_meal"])
def test_a_run_values_one_live_in_board(second: str) -> None:
    """Each event is worth the whole month: a second one would count twice."""
    first = BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=True)
    other = BoardTakenEvent(_DAY, live_in=second, live_in_charged=True)
    with pytest.raises(InvalidInputError, match=rf"^.*\(lodging, {second}\)"):
        _run(first, other)


def test_counted_meals_go_with_a_live_in_board() -> None:
    """Meals paid one by one are a different board: two events, both withheld."""
    lodging = BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=True)
    meals = BoardTakenEvent(_DAY, meals=2, meal_price=Decimal(5))

    assert _run(lodging, meals).period_net == _run(lodging).period_net - 10


def test_an_unstated_charge_blocks_and_moves_nothing() -> None:
    """Neither withheld nor in the TFR base, with a missing_fact blocker."""
    plain = _run()
    board = _run(BoardTakenEvent(_DAY, live_in="board_and_lodging"))

    assert not _decisions(board)
    assert board.period_net == plain.period_net
    assert _tfr(board) == _tfr(plain)
    issue = _issue(board, CHARGE_UNSTATED)
    assert issue.blocks
    assert issue.fact == "live_in_charged"
    assert issue.cause is IssueCause.FACT
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.capability == "board_price"
    assert issue.message == (
        "whether the worker pays the live-in board_and_lodging is not stated "
        "(BoardTakenEvent.live_in_charged): neither withheld from the net pay "
        "nor added to the TFR base"
    )
    assert LODGING_FRINGE not in _codes(board)


def test_the_notices_of_the_share_and_of_the_lodging() -> None:
    """The CCNL share and the free lodging's fringe benefit, both notices."""
    board = _run(BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=False))
    share, fringe = _issue(board, LOCAL_RULE_UNSTATED), _issue(board, LODGING_FRINGE)

    for notice in (share, fringe):
        assert not notice.blocks
        assert notice.status is CalculationStatus.PROVISIONAL
        assert notice.cause is IssueCause.CONDITION
        assert notice.capability == "board_price"
        assert notice.fact is None
    assert share.message == (
        "the live-in lodging is valued at the share of the pay the CCNL sets "
        "without local rules (Commercio art. 233); a provincial rule in force "
        "stands in for it: state BoardTakenEvent.live_in_value"
    )
    assert fringe.message == (
        "the lodging is a fringe benefit of art. 51 c. 4 lett. c TUIR (rendita "
        "catastale and the employer's expenses, not its CCNL value): state it "
        "as a FringeEvent, or the tax and INPS bases leave it out"
    )


def test_the_decision_records_what_the_value_is_computed_from() -> None:
    """The kind, the pay and the divisor of the share."""
    board = _run(BoardTakenEvent(_DAY, live_in="two_meals", live_in_charged=True))
    (decision,) = _decisions(board)

    assert decision.inputs == {
        "live_in": "two_meals",
        "retribuzione_di_fatto": _PAY,
        "divisor": Decimal(3),
    }
    assert decision.rule == "ccnl/commercio-confcommercio:board_price"


def test_a_ccnl_without_the_shares_or_a_run_without_pay_asks_for_the_value() -> None:
    """Turismo values no live-in board; no pay chain, no share of it."""
    with pytest.raises(
        InvalidInputError, match=r"state BoardTakenEvent\.live_in_value"
    ):
        _run(
            BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=True),
            employment=replace(
                _EMPLOYMENT, ccnl_id="turismo-federalberghi", level_code="4"
            ),
        )
    event = BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=True)
    with pytest.raises(InvalidInputError, match="no live-in lodging"):
        live_in_value(event, HourlyTerms())
    commercio = HourlyTerms(ccnl=load_ccnl("commercio-confcommercio"))
    with pytest.raises(InvalidInputError, match="no pay to value"):
        live_in_value(event, commercio)


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"live_in": "half_board"}, "BoardTakenEvent.live_in"),
        ({"live_in": "lodging", "meals": 2}, "BoardTakenEvent.live_in"),
        (
            {"live_in": "lodging", "live_in_charged": 1},
            "BoardTakenEvent.live_in_charged",
        ),
        (
            {"live_in": "lodging", "live_in_value": Decimal(0)},
            "BoardTakenEvent.live_in_value",
        ),
        ({"meals": 1, "live_in_charged": True}, "BoardTakenEvent.live_in_charged"),
        ({"meals": 1, "live_in_value": Decimal(5)}, "BoardTakenEvent.live_in_value"),
    ],
)
def test_the_event_rejects_a_wrong_live_in_board(
    kwargs: dict[str, object], field: str
) -> None:
    """A kind not in the CCNL, counts with it, or a wrong live-in field.

    A charge not a bool, a value not above zero, a live-in field without
    the kind.
    """
    with pytest.raises(InvalidInputError) as error:
        BoardTakenEvent(_DAY, **kwargs)  # type: ignore[arg-type]
    assert error.value.field == field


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


def _notice(*boards: BoardTakenEvent) -> Decimal:
    """Return the notice indemnity of a dismissal of March.

    Returns:
        The month of a worker in force from 2026, 20 days of notice.
    """
    period = EmploymentPeriod(
        _HIRED,
        date(2026, 3, 31),
        ended_by=TerminationCause.DISMISSAL,
        just_cause=False,
    )
    act = NoticeIndemnityEvent(date(2026, 3, 31))
    result = _run(
        act, *boards, employment=replace(_EMPLOYMENT, employment_period=period)
    )
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_notice" and "unworked_days" in d.inputs
    )
    assert decision.amount is not None
    return decision.amount


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("kind", "value"),
    [("board_and_lodging", "891.875"), ("lodging", "356.75")],
)
def test_the_free_board_is_in_the_notice_indemnity(kind: str, value: str) -> None:
    """Art. 2121 c. 3 c.c.: the value enters by the month, without 13th and 14th.

    Level 4, 20 days: 1,783.75 x 14 / 12 x 20 / 30 = 1,387.36.  Board and
    lodging add 891.88 x 20 / 30 = 594.59, the lodging 356.75 x 20 / 30.
    """
    plain = _notice()
    free = _notice(BoardTakenEvent(_DAY, live_in=kind, live_in_charged=False))

    assert plain == Decimal("1387.36")
    monthly = (_PAY * 14 / 12 + money(Decimal(value))) * 20 / 30
    assert free == money(monthly)


@pytest.mark.parametrize("charged", [True, None])
def test_only_a_free_board_is_in_the_notice(charged: bool | None) -> None:
    """A board the worker pays is no pay; an unstated charge moves nothing."""
    board = BoardTakenEvent(_DAY, live_in="lodging", live_in_charged=charged)
    assert _notice(board) == _notice() > 0


def test_the_value_of_the_free_boards() -> None:
    """Counted meals and other events add nothing; two boards add up."""
    terms = HourlyTerms()
    lodging = BoardTakenEvent(
        _DAY, live_in="lodging", live_in_charged=False, live_in_value=Decimal(150)
    )
    meals = BoardTakenEvent(_DAY, meals=2, meal_price=Decimal(5))

    assert free_board_value((meals, "other"), terms) == 0
    assert free_board_value((meals, lodging, lodging), terms) == 300
