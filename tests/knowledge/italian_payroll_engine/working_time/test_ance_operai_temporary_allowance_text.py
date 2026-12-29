"""Edilizia ANCE operai: the temporary territorial allowance of a trasferta.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF p. 25,
Art. 21 A: the minimo, the contingenza, the indennità territoriale and the
trasferta of the province of origin "non può essere inferiore al trattamento
complessivamente derivante dall'applicazione di minimo di paga base, indennità
di contingenza e indennità territoriale della circoscrizione in cui si svolgono
i lavori".

At level 3 in March 2026 the indennità territoriale is 1.280 an hour at Lecce and
1.50 at Milano, 0.22 more: 1.76 on eight hours, 17.60 on ten days.  At the row b)
0.909 and 1.04: 1.048 a day.  The diaria of a day without the night at Lecce is
10% of 12.677225 x 8, 10.14, and covers it.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_AWAY = TravelAllowanceEvent(
    date(2026, 3, 2),
    10,
    outside_municipality=True,
    meals_lodging="both",
    overnight=True,
    worked_hours=Decimal(8),
    host_province="IT-MI",
)


def _paid(worker: str, event: TravelAllowanceEvent, province: str) -> Decimal:
    result = building_payslip(
        f"edilizia-ance {worker}", hours=176, events=(event,), province=province
    )
    return next(i.amount for i in result.pay_items if "_evt0" in i.item_id)


@pytest.mark.parametrize(
    ("worker", "origin", "host", "pay"),
    [
        ("3 operaio", "IT-LE", "IT-MI", "17.60"),
        ("D1 operaio", "IT-LE", "IT-MI", "10.48"),
        ("3 operaio", "IT-MI", "IT-LE", "0"),
        ("3 operaio", "IT-MI", "IT-MI", "0"),
        # the 15% of the railway works stands for the diaria
        ("3 operaio armamento_ferroviario", "IT-LE", "IT-MI", "0"),
    ],
    ids=["higher", "row_b", "lower", "same", "railway"],
)
def test_the_days_with_the_night(worker: str, origin: str, host: str, pay: str) -> None:
    """No diaria on those days: the whole gap is due."""
    event = replace(_AWAY, host_province=host)
    assert _paid(worker, event, origin) == Decimal(pay)


def test_the_diaria_covers_the_gap() -> None:
    """10.14 a day of diaria is more than 1.76: ten days pay 101.40."""
    event = replace(_AWAY, meals_lodging="none", overnight=False)
    assert _paid("3 operaio", event, "IT-LE") == Decimal("101.40")


def test_a_diaria_below_the_gap() -> None:
    """A diaria of 1.00 agreed for the days with the night leaves 0.76 a day."""
    event = replace(_AWAY, daily_amount=Decimal(1))
    assert _paid("3 operaio", event, "IT-LE") == Decimal("17.60")


def test_it_is_ordinary_pay_out_of_the_tfr() -> None:
    """17.60 in the INPS base; Art. 33 (p. 35) does not list it."""
    without, with_event = (
        building_payslip(
            "edilizia-ance 3 operaio", hours=176, events=events, province="IT-LE"
        )
        for events in ((), (_AWAY,))
    )
    assert with_event.period_gross - without.period_gross == Decimal("17.60")
    inps = [
        next(i.amount for i in r.pay_items if i.item_id.startswith("inps_employee"))
        for r in (without, with_event)
    ]
    # 9.49% of 17.60 is 1.67, on a base INPS rounds to the euro
    assert abs(inps[1] - inps[0] - Decimal("1.67")) <= Decimal("0.05")


@pytest.mark.parametrize(
    ("event", "origin", "message"),
    [
        (replace(_AWAY, worked_hours=None), "IT-LE", "state worked_hours"),
        (replace(_AWAY, host_province="IT-TP"), "IT-LE", "in the province IT-TP"),
        # the table of Firenze prints no amount before September 2026
        (replace(_AWAY, host_province="IT-FI"), "IT-LE", "in the province IT-FI"),
    ],
    ids=["hours", "no_table", "no_amount"],
)
def test_what_the_comparison_needs(
    event: TravelAllowanceEvent, origin: str, message: str
) -> None:
    """The hours of the days and the amounts of the two provinces."""
    with pytest.raises(MissingRuleError, match=message):
        _paid("3 operaio", event, origin)


def test_the_province_is_a_code() -> None:
    """The field is named in the refusal."""
    with pytest.raises(InvalidInputError, match="host_province must be") as error:
        replace(_AWAY, host_province="Milano")
    assert error.value.field == "TravelAllowanceEvent.host_province"
    assert error.value.feature == "travel_allowance"
