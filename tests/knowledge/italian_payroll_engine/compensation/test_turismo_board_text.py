"""Federalberghi, Allegato 1 lett. d (renewal of 5 July 2024, p. 58): board.

"il lavoratore che usufruira' delle somministrazioni dei pasti e
dell'alloggio corrispondera' il relativo prezzo": from 1 January 2026 a lunch
or dinner 1.05, a breakfast 0.19, an overnight stay 1.17.  Lett. e: it does
not count for any contractual or insurance purpose, so it comes off the net
pay alone.  Nota a verbale: a higher provincial price in force stays the price.
"""

from __future__ import annotations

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
    PeriodResult,
)
from italian_payroll_engine.events import BoardTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_DAY = date(2026, 3, 10)


def _march(*events: BoardTakenEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                seniority=new_hire(2026),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("taken", "price"),
    [
        (BoardTakenEvent(_DAY, meals=20), "21.00"),
        (BoardTakenEvent(_DAY, breakfasts=20), "3.80"),
        (BoardTakenEvent(_DAY, overnights=30), "35.10"),
        (BoardTakenEvent(_DAY, meals=20, meal_price=Decimal("1.50")), "30.00"),
    ],
    ids=["lunches", "breakfasts", "overnights", "higher-provincial-price"],
)
def test_the_price_of_the_board_comes_off_the_net(
    taken: BoardTakenEvent, price: str
) -> None:
    """20 x 1.05, 20 x 0.19, 30 x 1.17, and 20 x 1.50 of a province."""
    plain, board = _march(), _march(taken)

    assert board.period_gross == plain.period_gross
    assert plain.period_net - board.period_net == Decimal(price)
