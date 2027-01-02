"""Commercio art. 233 values the month of board on cash pay unless stated locally."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.board.live_in.rules import (
    free_board_value,
    live_in_value,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import BoardTakenEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_D = Decimal
_START = date(2024, 4, 1)
_DAY = date(2026, 3, 10)


def _terms() -> HourlyTerms:
    """Set different full-time and run chains so only the worker's cash pay counts.

    Returns:
        Commercio terms on €1200.005 base, €40 seniority, €100 cash and €50 in kind.
    """
    cash = TimeSeries(
        periods=(ValidityPeriod(value=_D(100), valid_from=_START, valid_until=None),)
    )
    in_kind = TimeSeries(
        periods=(ValidityPeriod(value=_D(50), valid_from=_START, valid_until=None),)
    )
    return HourlyTerms(
        ccnl=load_ccnl("commercio-confcommercio"),
        chain=MonthlyPayChain(_D(2400), _D(80), ()),
        pay_chain=MonthlyPayChain(
            _D("1200.005"),
            _D(40),
            (
                (
                    Allowance(code="cash", description="cash allowance", monthly=cash),
                    _D(100),
                ),
                (
                    Allowance(
                        code="board",
                        description="board in kind",
                        monthly=in_kind,
                        in_kind=True,
                    ),
                    _D(50),
                ),
            ),
        ),
    )


@pytest.mark.parametrize(
    ("kind", "divisor", "amount"),
    [
        ("board_and_lodging", 2, "670.01"),
        ("two_meals", 3, "446.67"),
        ("one_meal", 4, "335.00"),
        ("lodging", 5, "268.00"),
    ],
)
def test_contractual_board_shares_use_the_workers_rounded_cash_pay(
    kind: str,
    divisor: int,
    amount: str,
) -> None:
    """Apply the art. 233 divisor to €1340.01 in cash, not the full-time pay."""
    event = BoardTakenEvent(_DAY, live_in=kind, live_in_charged=False)
    terms = _terms()
    result = live_in_value(event, terms)
    assert result.amount == _D(amount)
    assert free_board_value((event,), terms) == _D(amount)
    assert result.inputs == {
        "live_in": kind,
        "retribuzione_di_fatto": _D("1340.01"),
        "divisor": _D(divisor),
    }
    notice, *lodging = result.issues
    assert notice.code == "live_in_board_local_rule_unstated"
    assert notice.status is CalculationStatus.PROVISIONAL
    assert not notice.blocks
    assert (notice.capability, notice.blocks) == ("board_price", False)
    assert "a provincial rule in force stands in for it" in notice.message
    if kind in {"board_and_lodging", "lodging"}:
        (fringe,) = lodging
        assert fringe.code == "live_in_lodging_fringe_benefit"
        assert not fringe.blocks
        assert (
            "rendita catastale and the employer's expenses, not its CCNL value"
            in fringe.message
        )
    else:
        assert not lodging


@pytest.mark.parametrize("day", [date(2024, 4, 1), date(2024, 4, 2)])
def test_the_contractual_share_applies_starting_on_its_effective_date(
    day: date,
) -> None:
    """From April 1 the one-meal rule is one quarter of €1340.01."""
    event = BoardTakenEvent(day, live_in="one_meal", live_in_charged=True)
    assert live_in_value(event, _terms()).amount == _D("335.00")


@pytest.mark.parametrize(
    ("day", "has_contract", "words"),
    [
        (date(2024, 3, 31), True, "values no live-in one_meal on 2024-03-31"),
        (_DAY, False, "values no live-in one_meal on 2026-03-10"),
        (_DAY, True, "run has no pay to value the live-in board on"),
    ],
)
def test_a_missing_share_or_pay_cannot_value_board(
    day: date, has_contract: bool, words: str
) -> None:
    """Without a stated value, a clause in force and cash pay are required."""
    terms = HourlyTerms(
        ccnl=load_ccnl("commercio-confcommercio") if has_contract else None
    )
    with pytest.raises(InvalidInputError, match=words) as caught:
        live_in_value(BoardTakenEvent(day, live_in="one_meal"), terms)
    assert caught.value.field == "BoardTakenEvent.live_in_value"
    assert caught.value.feature == "board_price"


@pytest.mark.parametrize("charged", [None, False, True])
def test_local_lodging_value_overrides_the_ccnl_and_only_free_board_counts(
    charged: bool | None,
) -> None:
    """The local €123.455 rounds to €123.46; only a known free lodging counts."""
    value = _D("123.455")
    terms = HourlyTerms()
    event = BoardTakenEvent(
        _DAY, live_in="lodging", live_in_charged=charged, live_in_value=value
    )
    result = live_in_value(event, terms)
    assert result.amount == _D("123.46")
    assert result.inputs == {"live_in": "lodging", "stated_value": value}
    (issue,) = result.issues
    assert issue.capability == "board_price"
    if charged is None:
        assert issue.code == "live_in_board_charge_unstated"
        assert issue.fact == "live_in_charged"
        assert issue.blocks
        assert issue.status is CalculationStatus.INCOMPLETE
    else:
        assert issue.code == "live_in_lodging_fringe_benefit"
        assert not issue.blocks
        assert ("less what the worker pays for it" in issue.message) is charged
    assert free_board_value((event,), terms) == (
        _D("123.46") if charged is False else _D(0)
    )
