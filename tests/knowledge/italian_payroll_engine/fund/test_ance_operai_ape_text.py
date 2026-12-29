"""The A.P.E. contribution of the building operai: regional rate and minimum.

CCNL edilizia industria, coordinated text of 2025: art. 29 (PDF p. 33) "Il
contributo è computato sugli elementi della retribuzione di cui al punto 3)
dell'art. 24"; the rates of the regions from 1 October 2025 are in Allegato 49
(pp. 333-336).  Allegato 34 (p. 296): the contribution is owed "su un minimo di
140 ore", "a 160 ore dal 1° ottobre 2024"; the accord of 31 January 2018 makes it
a sum in euro for each worker (tabella 2: 30.00 at 2.5% on 120 hours, so 10.00 an
hour) and leaves it out (point 4) for a hire after the 13th, an end before the
19th and absences of at least 60 hours in the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TypedDict, Unpack

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_WORKER = "edilizia-ance 3 operaio"


class _Dates(TypedDict, total=False):
    hired: date
    ended: date


def _ape(
    province: str, hours: int, weekly: int | None = None, **dates: Unpack[_Dates]
) -> Decimal:
    result = building_payslip(
        _WORKER, hours=hours, province=province, weekly=weekly, **dates
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("ape_")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("province", "expected"),
    [
        # (8.40 + 3.00) x 176 = 2,006.40, x 2.63% and x 2.52%
        ("IT-MO", "52.77"),
        ("IT-AN", "50.56"),
        # no ITS of Firenze is known for March 2026; x 2.75%
        ("IT-FI", "55.18"),
        # plus an ITS of 1.48, 1.37 and 1.35 an hour; x 3.16%, 2.18%, 3.02%
        ("IT-UD", "71.63"),
        ("IT-CA", "49.00"),
        ("IT-PG", "67.77"),
    ],
    ids=["IT-MO", "IT-AN", "IT-FI", "IT-UD", "IT-CA", "IT-PG"],
)
def test_a_month_of_a_province_without_a_cassa_table(
    province: str, expected: str
) -> None:
    """The regional rate on the elements of art. 24 point 3."""
    assert _ape(province, 176) == Decimal(expected)


@pytest.mark.parametrize(
    ("hours", "weekly", "expected"),
    [
        # 1,600.00 x 3.04% = 48.64, to the euro
        (120, None, "49"),
        # a half time of 88 hours: no reduction
        (88, 20, "49"),
        # 173.33 - 112 = 61.33 hours of absence: 8.40, 3.00, the EDR 0.06
        # and the ITS 1.49, x 112 = 1,450.40, x 3.04%
        (112, None, "44.09"),
    ],
    ids=["short_month", "half_time", "sixty_hours_away"],
)
def test_the_least_contribution_of_vicenza(
    hours: int, weekly: int | None, expected: str
) -> None:
    """160 hours at 10.00 euro, unless 60 hours are of absence."""
    assert _ape("IT-VI", hours, weekly) == Decimal(expected)


@pytest.mark.parametrize(
    ("dates", "least"),
    [
        ({"hired": date(2026, 3, 13)}, True),
        ({"hired": date(2026, 3, 14)}, False),
        ({"ended": date(2026, 3, 19)}, True),
        ({"ended": date(2026, 3, 18)}, False),
    ],
    ids=["hired_13", "hired_14", "ended_19", "ended_18"],
)
def test_a_month_begun_or_ended_inside(dates: _Dates, least: bool) -> None:
    """Point 4: "successivo al giorno 13", "antecedente il giorno 19"."""
    paid = _ape("IT-VI", 100, **dates)
    assert (paid == Decimal(49)) is least
    assert paid > 0


def test_the_hours_not_stated() -> None:
    """Without the hours the month has a blocker, and no least contribution."""
    result = building_payslip(
        _WORKER, province="IT-MO", run=PayrollRun.regular(2026, 3)
    )
    assert not [i for i in result.pay_items if i.item_id.startswith("ape_")]
