"""Chimica-farmaceutica: the incentives and the diaria of the operatori di vendita.

Text of 19 July 2018 (PDF 614506cd0a95):

- Appendix 3, art. 31 point 1 (p. 364): "Per l'Operatore di Vendita, retribuito anche
  con elementi incentivanti, la determinazione del trattamento retributivo per ferie e
  13a mensilità terrà conto della media mensile di tali elementi percepiti nei 12 mesi
  precedenti"; art. 16 point 2 (p. 72): "la retribuzione giornaliera è ragguagliata a
  8/175 della retribuzione mensile".  With an average of 300.00, a day is 300 x 8 / 175
  = 13.71, five days 68.57, a whole tredicesima 300.00;
- art. 19 point 2 (p. 74): "La diaria fissa, escluse le spese di trasporto, costituirà
  ad ogni effetto per il 50% parte integrante della retribuzione"; for the days "di
  mancato viaggio [...] un'indennità nella misura di 2/5 della diaria": of 40.00 a day,
  16.00.

A level D of September 2026 is paid 2,420.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import CommissionFacts
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_SALES = {"roles": frozenset({"operatore_vendita"})}
_AVERAGE = {"commission": CommissionFacts(twelve_month_average=Decimal(300))}
_DAY = date(2026, 9, 7)
_FERIE = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(5))


def _paid(result: PeriodResult, kind: str) -> Decimal:
    return sum((i.amount for i in result.pay_items if i.kind == kind), Decimal(0))


@pytest.mark.parametrize(
    ("sector", "amount"),
    [("chimica", "68.57"), ("fibre", "68.57"), ("abrasivi", "69.36")],
    ids=["chimica", "fibre", "abrasivi"],
)
def test_the_incentives_in_the_ferie(sector: str, amount: str) -> None:
    """Five days: 300 x 40 / 175, over 173 for the Abrasivi (p. 72)."""
    plain = month(9, sector=sector, events=(_FERIE,))
    paid = month(9, sector=sector, events=(_FERIE,), employment=_SALES, facts=_AVERAGE)

    assert paid.period_gross - plain.period_gross == Decimal(amount)


def test_the_incentives_in_the_ferie_left() -> None:
    """The twelfth of the month, 20 / 12 days: 300 x 1.6667 / 21.875."""
    hired, ended = date(2026, 1, 1), date(2026, 9, 30)
    plain = month(9, hired=hired, ended=ended)
    paid = month(9, hired=hired, ended=ended, employment=_SALES, facts=_AVERAGE)
    kind = "leave_settlement_item"

    assert _paid(paid, kind) - _paid(plain, kind) == Decimal("22.86")


def test_the_incentives_in_the_tredicesima() -> None:
    """The whole average."""
    paid = month(12, kind="thirteenth", employment=_SALES, facts=_AVERAGE)

    assert paid.period_gross == Decimal("2720.26")


def test_the_average_must_be_stated() -> None:
    """The ferie of the role are blocked without it, a month at work is not."""
    away = month(9, events=(_FERIE,), employment=_SALES)
    code = "commission_twelve_month_average_unknown"

    assert code in {i.code for i in away.issues}
    assert code not in {i.code for i in month(9, employment=_SALES).issues}


@pytest.mark.parametrize(
    ("level", "sector", "roles"),
    [
        ("D1", None, frozenset()),
        ("D", "lubrificanti", frozenset({"operatore_vendita"})),
    ],
    ids=["no-role", "lubrificanti"],
)
def test_who_is_no_sales_operator(
    level: str, sector: str | None, roles: frozenset[str]
) -> None:
    """The average is refused, never ignored."""
    with pytest.raises(InvalidInputError):
        month(9, level, sector, employment={"roles": roles}, facts=_AVERAGE)


def _travel(*, not_travelled: bool = False) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=10,
        outside_municipality=not not_travelled,
        meals_lodging="none",
        daily_amount=Decimal(40),
        not_travelled=not_travelled,
    )


@pytest.mark.parametrize(
    ("level", "sector", "not_travelled", "amount", "tfr"),
    [
        ("D1", None, False, 400, "14.81"),
        ("D1", None, True, 160, "5.12"),
        ("D", "lubrificanti", True, 160, "5.13"),
    ],
    ids=["travelled", "not-travelled", "lubrificanti"],
)
def test_the_diaria(
    level: str, sector: str | None, amount: int, tfr: str, *, not_travelled: bool
) -> None:
    """Ten days, half in the TFR base: 200 / 13.5 = 14.81, 80 / 13.5 = 5.93.

    The days not travelled bear the contributions: 0.5% of 160.00 is taken off
    (L. 297/1982 art. 3), 5.13 before the rounding of the month.
    """
    event = _travel(not_travelled=not_travelled)
    plain = month(9, level, sector, employment=_SALES)
    paid = month(9, level, sector, employment=_SALES, events=(event,))
    kind = "tfr_accrual_item"

    assert _paid(paid, "travel_allowance_item") == amount
    assert _paid(paid, kind) - _paid(plain, kind) == Decimal(tfr)


def test_a_day_not_travelled_needs_the_role() -> None:
    """The others have no diaria for it."""
    with pytest.raises(MissingRuleError, match="days not travelled"):
        month(9, events=(_travel(not_travelled=True),))


def test_half_of_the_diaria_in_the_tredicesima() -> None:
    """400.00 of monthly average: 200.00."""
    facts = {**_AVERAGE, "agreed_diaria_average": Decimal(400)}
    paid = month(12, kind="thirteenth", employment=_SALES, facts=facts)

    assert paid.period_gross == Decimal("2920.26")
