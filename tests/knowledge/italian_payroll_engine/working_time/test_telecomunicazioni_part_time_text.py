"""Telecomunicazioni art. 18 cc. 5, 7 and 8: pay and added hours of part time.

Coordinated text of the CCNL of 11 November 2025, PDF pp. 29-30: pay "sulla base
del rapporto tra orario ridotto e il corrispondente orario ordinario";
supplementary hours "con una quota oraria della retribuzione maggiorata del 20%
per le prestazioni rientranti nell'ambito del 50% dell'orario giornaliero ed
annuo e del 24% per le prestazioni eccedenti nel mese tale limite"; hours moved
or added by the elastic clause with "una maggiorazione del 15% della
retribuzione oraria globale di fatto".

Level C1, 20 hours of 40: 994.37 a month.  The hour is 1,988.73 over 173,
11.4956: ten supplementary hours are 137.95 at 20% and 142.54 at 24%, past half
of the 86.67 agreed hours of the month.  Four hours moved are 6.90 (the 15%
alone), four added 52.88.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_K = OvertimeKind
_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


@pytest.mark.parametrize(
    ("kind", "hours", "before", "paid"),
    [
        (_K.SUPPLEMENTARY, 10, 0, "137.95"),
        (_K.SUPPLEMENTARY, 10, 50, "142.54"),
        (_K.ELASTIC_PLACEMENT, 4, None, "6.90"),
        (_K.ELASTIC_INCREASE, 4, None, "52.88"),
    ],
    ids=["within-half", "past-half", "moved", "added"],
)
def test_added_hours(
    kind: OvertimeKind, hours: int, before: int | None, paid: str
) -> None:
    """The hours of one day, after those already done in the month."""
    event = OvertimeEvent(
        date(2026, 3, 12),
        Decimal(hours),
        kind=kind,
        supplementary_hours_before=None if before is None else Decimal(before),
        agreed_monthly_hours=None if before is None else Decimal("86.67"),
    )

    assert events_pay(run_tlc(employment=_HALF, events=(event,))) == [paid]


def test_the_pay_follows_the_hours() -> None:
    """Half of 1,948.73 and half of 40.00."""
    paid = cents(run_tlc(employment=_HALF), "base_salary", "allowance_ERS_SETTORE")

    assert list(paid.values()) == ["974.37", "20.00"]
