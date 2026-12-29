"""Edilizia ANCE operai: the 104 hours of the marriage leave.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF p. 33,
Art. 28: "un periodo di congedo della durata di quindici giorni consecutivi di
calendario con diritto al trattamento economico di cui al punto 3) dell'art. 24
per 104 ore".  Point 3 (p. 30) is minimo, ex contingenza and indennità
territoriale di settore: no EDR, no 10% of the caposquadra.

In March 2026 level 3 has 1,452.56 and 519.16 over 173, 11.397225 an hour: 104
hours are 1,185.31.  INPS pays seven twenty-sixths of the month of that hour,
1,971.72 x 7 / 26 = 530.85, and the firm the other 654.46.  At Napoli 1.439 an
hour more: 12.836225 x 104 = 1,334.97 and x 173 x 7 / 26 = 597.87.  The row b)
is 5.81 and 512.87 / 208 an hour, 8.275721: 860.67 and, over 208, 463.44.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisabilityPermitEvent, InsuredPermitKind
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_LEAVE = DisabilityPermitEvent(
    tuple(date(2026, 3, day) for day in range(2, 17)), kind=InsuredPermitKind.MARRIAGE
)


@pytest.mark.parametrize(
    ("worker", "province", "weekly", "inps", "firm"),
    [
        ("3 operaio", None, None, "530.85", "654.46"),
        ("3 operaio caposquadra", None, None, "530.85", "654.46"),
        ("3 operaio", "IT-NA", None, "597.87", "737.10"),
        # half of 1,185.31 and of 530.85
        ("3 operaio", None, 20, "265.42", "327.24"),
        ("D1 operaio", None, None, "463.44", "397.24"),
    ],
    ids=["level_3", "caposquadra", "napoli", "half_time", "row_b"],
)
def test_the_hours_of_the_leave(
    worker: str, province: str | None, weekly: int | None, inps: str, firm: str
) -> None:
    """Art. 28: the pay of 104 hours, the INPS allowance taken off the firm."""
    paid = {
        i.item_id.split("_evt0_")[-1]: i.amount
        for i in building_payslip(
            f"edilizia-ance {worker}",
            hours=88,
            events=(_LEAVE,),
            province=province,
            weekly=weekly,
        ).pay_items
    }
    assert (paid["inps"], paid["intg"]) == (Decimal(inps), Decimal(firm))


def test_the_leave_is_paid_once() -> None:
    """The month of the last days alone pays nothing of a leave begun before."""
    leave = DisabilityPermitEvent(
        tuple(date(2026, 3, day) for day in range(20, 32))
        + tuple(date(2026, 4, day) for day in range(1, 4)),
        kind=InsuredPermitKind.MARRIAGE,
    )
    april = building_payslip("edilizia-ance 3 operaio", 4, hours=160, events=(leave,))
    assert not [i for i in april.pay_items if "_evt0_" in i.item_id]


def test_the_leave_is_in_the_tfr_base() -> None:
    """Art. 33 (p. 35) lists the elements: 1,185.31 / 13.5 less 0.5% of 654.46.

    87.80 less the 3.27 the worker's 0.50% of the INPS base takes off: 84.53,
    and each payslip rounds to the cent.
    """
    without, with_leave = (
        next(
            i.amount
            for i in building_payslip(
                "edilizia-ance 3 operaio", hours=88, events=events
            ).pay_items
            if i.item_id.startswith("tfr")
        )
        for events in ((), (_LEAVE,))
    )
    assert abs(with_leave - without - Decimal("84.53")) <= Decimal("0.01")
