"""The price of the board a worker took, withheld from the net pay.

Turismo Federalberghi Allegato 1 lett. d (renewal of 5 July 2024, p. 58):
from 1 January 2026 a lunch 1.05, a breakfast 0.19, an overnight stay 1.17.
FIPE Allegato C c. 2 (CCNL of 8 February 2018, p. 201): 0.85 plus four
increases of 0.20, 1.65 a meal from 2021.  The price "non è valutabile ai
fini contrattuali ed assicurativi": it changes no taxable base.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.board.price.handlers import (
    _ccnl_price,
)
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

_DAY = date(2026, 1, 15)


def _run(ccnl_id: str, *events: BoardTakenEvent) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=1),
            payment_date=date(2026, 1, 27),
            ccnl_id=ccnl_id,
            level_code="6",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _withheld(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.PERSONAL_WITHHOLDINGS
            and e.source_item_id.startswith("board_price_")
        ),
        Decimal(0),
    )


@pytest.mark.census("turismo-federalberghi")
def test_the_turismo_board_comes_off_the_net_only() -> None:
    """20 x 1.05 + 20 x 0.19 + 31 x 1.17 = 61.07, the gross unchanged."""
    plain = _run("turismo-federalberghi")
    board = _run(
        "turismo-federalberghi",
        BoardTakenEvent(_DAY, meals=20, breakfasts=20, overnights=31),
    )

    assert _withheld(board) == Decimal("61.07")
    assert board.period_gross == plain.period_gross
    assert board.period_net == plain.period_net - Decimal("61.07")
    (decision,) = [d for d in board.decisions if d.capability == "board_price"]
    assert decision.inputs == {
        "meals": Decimal(20),
        "meal_price": Decimal("1.05"),
        "breakfasts": Decimal(20),
        "breakfast_price": Decimal("0.19"),
        "overnights": Decimal(31),
        "overnight_price": Decimal("1.17"),
    }


@pytest.mark.census("turismo-federalberghi")
def test_a_higher_provincial_price_stands_in_for_the_ccnl_one() -> None:
    """Allegato 1 nota a verbale: a higher provincial price stays the price.

    It is raised by at most 0.20 a lunch from 2026; a provincial lunch at
    1.25 with the national breakfast: 10 x 1.25 + 10 x 0.19 = 14.40.
    """
    event = BoardTakenEvent(_DAY, meals=10, breakfasts=10, meal_price=Decimal("1.25"))

    assert _withheld(_run("turismo-federalberghi", event)) == Decimal("14.40")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_fipe_meal_or_the_local_price() -> None:
    """22 meals at 1.65 = 36.30; at a company price of 2.00, 44.00."""
    ccnl = "pubblici-esercizi-fipe-angem"

    assert _withheld(_run(ccnl, BoardTakenEvent(_DAY, meals=22))) == Decimal("36.30")
    assert _withheld(
        _run(ccnl, BoardTakenEvent(_DAY, meals=22, meal_price=Decimal(2)))
    ) == Decimal("44.00")


def test_a_ccnl_without_the_price_asks_for_it() -> None:
    """FIPE sets no breakfast price; Commercio no board at all."""
    with pytest.raises(InvalidInputError, match="no price of a breakfast"):
        _run("pubblici-esercizi-fipe-angem", BoardTakenEvent(_DAY, breakfasts=1))
    with pytest.raises(InvalidInputError, match=r"state BoardTakenEvent\.meal_price"):
        _ccnl_price(None, "meal", _DAY)


@pytest.mark.census("uneba-uneba")
def test_a_month_of_lodging() -> None:
    """UNEBA art. 49: 23.00 a month; a price of the firm stands in for it."""
    ccnl = "uneba-uneba"
    board = _run(ccnl, BoardTakenEvent(_DAY, lodging_months=1))
    (decision,) = [d for d in board.decisions if d.capability == "board_price"]

    assert _withheld(board) == Decimal("23.00")
    assert decision.inputs == {
        "lodging_months": Decimal(1),
        "lodging_month_price": Decimal("23.00"),
    }
    agreed = BoardTakenEvent(_DAY, lodging_months=1, lodging_month_price=Decimal(30))
    assert _withheld(_run(ccnl, agreed)) == Decimal("30.00")
    with pytest.raises(InvalidInputError, match="no price of a lodging month"):
        _run("turismo-federalberghi", BoardTakenEvent(_DAY, lodging_months=1))


def test_the_net_left_caps_the_board_and_reports_the_rest() -> None:
    """2000 meals at 1.65 = 3300.00, more than the net of the month."""
    result = _run("pubblici-esercizi-fipe-angem", BoardTakenEvent(_DAY, meals=2000))
    withheld = _withheld(result)

    assert Decimal(0) < withheld < Decimal("3300.00")
    assert result.period_net == Decimal(0)
    (issue,) = [i for i in result.issues if i.code == "board_price_residual"]
    assert str(Decimal("3300.00") - withheld) in issue.message
