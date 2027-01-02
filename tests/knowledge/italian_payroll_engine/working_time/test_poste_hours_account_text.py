"""Poste art. 32 c. II, p. 88, and annex 16, pp. 189-190: the hours account.

Art. 32: the worker rests the hours "entro i quattro mesi successivi"; those
not rested "verranno compensate con una maggiorazione del 15% della
retribuzione oraria ordinaria calcolata secondo i criteri di cui all'art. 74".
Annex 16, for the hours at the counters after closing: the same with 7%.

Art. 74, p. 145: a 156th of minimo and contingenza with the rateo of the 13th
and 14th.  Level C, December 2026: 1,957.42 x 14 / 12 / 156 = 14.638825 an
hour.  Ten hours of August: x 1.15 = 168.35, x 1.07 = 156.64; five of each
162.49; six left of ten 101.01.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    LeaveBucket,
    LeaveTakenEvent,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import LeaveBalance
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("poste-italiane-k700")

_ACCOUNT = LeaveBucket.BANCA_ORE


def _run(
    month: int,
    *events: WorkEvent,
    left: tuple[LeaveBalance, ...] = (),
    ended: date | None = None,
) -> PeriodResult:
    return run(
        "regular",
        month,
        ccnl="poste-italiane-k700",
        events=events,
        ended=ended,
        opening=fresh_tax_year(2026, leave_balances=left),
        employment={"level_code": "C"},
    )


def _banked(
    hours: str, *, kind: OvertimeKind = OvertimeKind.WEEKDAY, rate: str | None = None
) -> OvertimeEvent:
    multiplier = None if rate is None else Decimal(rate)
    day = date(2026, 8, 12)
    return OvertimeEvent(
        day, Decimal(hours), kind=kind, banked=True, multiplier=multiplier
    )


def _worked(*events: OvertimeEvent) -> tuple[LeaveBalance, ...]:
    """Bank the hours in August, which pays nothing for them.

    Returns:
        The account after August.
    """
    august = _run(8, *events)
    assert august.paid_gross == _run(8).paid_gross
    leave = august.closing_state.accrual.leave
    return tuple(b for b in leave.balances if b.bucket is _ACCOUNT)


def _paid(result: PeriodResult) -> Decimal:
    paid = (i.amount for i in result.pay_items if "leave_banca_ore" in i.item_id)
    return sum(paid, Decimal(0))


@pytest.mark.parametrize(
    ("events", "due"),
    [
        ((_banked("10"),), "168.35"),
        ((_banked("10", kind=OvertimeKind.NIGHT),), "168.35"),
        ((_banked("10", rate="1.07"),), "156.64"),
        ((_banked("5"), _banked("5", rate="1.07")), "162.49"),
    ],
    ids=["fifteen-percent", "night", "counter", "both"],
)
def test_the_hours_not_rested_are_paid_after_four_months(
    events: tuple[OvertimeEvent, ...], due: str
) -> None:
    """Art. 32 c. II and annex 16: the hours of August with the December pay."""
    december = _run(12, left=_worked(*events))
    assert _paid(december) == Decimal(due)
    assert "banked_overtime_paid_late" not in {i.code for i in december.issues}


@pytest.mark.parametrize("month", [9, 11], ids=["month-after", "third-month"])
def test_nothing_is_paid_before(month: int) -> None:
    """Art. 32 c. II: the rest may still come "entro i quattro mesi"."""
    assert _paid(_run(month, left=_worked(_banked("10")))) == 0


def test_rested_hours_are_not_paid() -> None:
    """Four of the ten hours are rested in December: 6 x 16.834649 = 101.01."""
    rest = LeaveTakenEvent(date(2026, 12, 9), _ACCOUNT, Decimal(4))
    december = _run(12, rest, left=_worked(_banked("10")))
    assert _paid(december) == Decimal("101.01")


def test_the_hours_left_at_the_end_are_paid() -> None:
    """An end on 31 October pays the ten hours at the same hour, out of the TFR."""
    ended = date(2026, 10, 31)
    october = _run(10, left=_worked(_banked("10")), ended=ended)
    assert _paid(october) == Decimal("168.35")
    bases = [
        next(d for d in r.decisions if d.capability == "tfr").inputs["base"]
        for r in (october, _run(10, ended=ended))
    ]
    assert bases[0] == bases[1]
