"""Legno arredamento: leave and permits, and the hour bank at its end.

CCNL of 2010: art. 32 (PDF pp. 80-81) four weeks of ferie by twelfths, paid at
the end of the employment; art. 20 (p. 65) 56 + 8 = 64 hours of reduction;
art. 21 (p. 66) four groups of 8 hours for the former holidays, by twelfths, "La
frazione di mese superiore a 15 giorni" a whole month.  CCNL of 2020, art. 20
(p. 27): 4 + 4 more hours on three shifts.  CCNL of 2016, art. 25 (p. 13):
hours still in the bank on 31 December of the next year "verranno retribuite
con la retribuzione in atto in quel momento".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")


@pytest.mark.parametrize(
    ("first", "roles", "ferie", "rol", "former"),
    [
        pytest.param(date(2026, 9, 1), (), "172.95", "69.18", "34.59", id="one-month"),
        pytest.param(
            date(2026, 9, 1),
            ("turni_3x8",),
            "172.95",
            "77.83",
            "34.59",
            id="three-shifts",
        ),
        pytest.param(
            date(2026, 9, 10), (), "172.95", "69.18", "34.59", id="from-the-10th"
        ),
    ],
)
def test_twelfths_paid_at_the_end(
    first: date, roles: tuple[str, ...], ferie: str, rol: str, former: str
) -> None:
    """AS1 to 30 September 2026, 2,257.04 a month, 12.97149 an hour.

    A twelfth: 20 / 12 x 2,257.04 / 21.75 = 172.95 of ferie; 64 / 12 = 5.3333
    hours, 69.18; 72 / 12 = 6 hours on three shifts, 77.83; 32 / 12 = 2.6667
    hours, 34.59.  Hired on the 10th, the
    21 days of September are a whole month.
    """
    result = month(
        "AS1",
        (2026, 9),
        employment={
            "employment_period": EmploymentPeriod(first, date(2026, 9, 30)),
            "roles": frozenset(roles),
        },
    )
    paid = {
        i.item_id.removeprefix("leave_").split("_2026")[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }

    assert paid == {
        "ferie": Decimal(ferie),
        "rol": Decimal(rol),
        "ex_festivita": Decimal(former),
    }


def test_eleven_days_are_no_month() -> None:
    """Hired on 20 September and out on the 30th: nothing accrues."""
    spell = EmploymentPeriod(date(2026, 9, 20), date(2026, 9, 30))
    result = month("AS1", (2026, 9), employment={"employment_period": spell})

    assert not [i for i in result.pay_items if i.item_id.startswith("leave_")]


@pytest.mark.parametrize(("number", "paid"), [(11, []), (12, ["129.71"])])
def test_the_hour_bank_ends_in_december(number: int, paid: list[str]) -> None:
    """Ten hours of 2025 left: 2,257.04 / 174 = 12.97149 x 10 = 129.71.

    A balance is in twelfths: 64 hours are 768, 54 taken are 648.
    """
    left = LeaveBalance(LeaveBucket.ROL, 2025, Decimal(768), Decimal(648))
    result = month(
        "AS1", (2026, number), opening=fresh_tax_year(2026, leave_balances=(left,))
    )

    assert [i.amount for i in result.pay_items if i.item_id.startswith("leave_")] == [
        Decimal(i) for i in paid
    ]
