"""The average commissions in the institutes of a whole run.

The hand figures are those of the text test of the clauses.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.commission.rules import (
    COMMISSION_AVERAGE,
    extra_month_commission,
    leave_commission,
    paid_absence_commission,
    with_commission,
)
from tests.unit.italian_payroll_engine.variable_pay.commission.window.test_rules import (  # noqa: E501
    _ALL,
    _COMMERCIO,
    _COOPERATIVE,
    _request,
)

pytestmark = pytest.mark.census("commercio-confcommercio")

_DAY = date(2026, 3, 9)
_MARCH = date(2026, 3, 31)
_FERIE = LeaveTakenEvent(_DAY, LeaveBucket.FERIE, Decimal(1))
_PERMIT = LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(8))
_WEEK = SicknessEpisode("E1", date(2026, 2, 27), date(2026, 3, 4))
_INJURY = WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 9))
_VIOLENCE = GenderViolenceLeaveEvent(days=(_DAY, date(2026, 3, 10)))
_TWO = (_DAY, date(2026, 3, 10))
_MONTHS = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30))


def test_the_chain_takes_the_average_as_an_allowance() -> None:
    """A last allowance outside part time and apprenticeship; zero adds none."""
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())

    assert with_commission(chain, Decimal(0)) is chain
    ((allowance, amount),) = with_commission(chain, Decimal(800)).allowances
    assert amount == Decimal(800)
    assert allowance.code == COMMISSION_AVERAGE == "commission_average"
    assert allowance.description == "average commissions (istituti riflessi)"
    assert allowance.part_time_proportionable is False
    assert allowance.apprenticeship_pct_relevant is False
    (period,) = allowance.monthly.periods
    assert (period.valid_from, period.valid_until) == (date.min, None)
    assert period.value == Decimal(800)


def test_a_regular_run_holds_no_whole_average() -> None:
    """Only the two extra months do."""
    amounts = [
        extra_month_commission(_COMMERCIO, _request("4", _ALL), kind)
        for kind in ("thirteenth", "fourteenth", "regular")
    ]
    assert amounts == [Decimal(2), Decimal(1), Decimal(0)]


@pytest.mark.parametrize(
    ("level", "events", "off", "absence"),
    [
        ("4", (_FERIE, _PERMIT), "187.14", "187.14"),
        ("OV1", (_FERIE, _PERMIT), "67.14", "67.14"),
        ("4", (_MONTHS,), "0", "780"),
        ("4", (_PERMIT, _MONTHS), "37.14", "817.14"),
        ("4", (_WEEK, _INJURY), "0", "210"),
        ("4", (_VIOLENCE,), "0", "60"),
        ("4", (PaternityLeaveEvent(_TWO),), "0", "60"),
        ("4", (AbsenceEvent(date(2026, 3, 2), Decimal(40)),), "0", "0"),
    ],
    ids=[
        "ferie-and-permit",
        "OV1",
        "whole-month",
        "both",
        "injury",
        "violence",
        "paternity",
        "unpaid",
    ],
)
def test_the_commissions_of_the_days_off(
    level: str, events: tuple[object, ...], off: str, absence: str
) -> None:
    """780: 30 a day, 37.14 for 8 hours of 168; the ferie of level 4 are 150.

    An illness to 4 March and an injury from the 4th to the 9th: the 2nd to
    the 9th without Sunday the 8th, seven days, 210.
    """
    facts = CommissionFacts(
        twelve_month_average=Decimal(780), leave_amount=Decimal(150)
    )
    request = _request(level, facts, events)
    request.weekly_hours = request.full_time_weekly_hours = None  # type: ignore[misc]

    assert leave_commission(_COMMERCIO, request, _MARCH) == Decimal(off)
    assert paid_absence_commission(_COMMERCIO, request, _MARCH) == Decimal(absence)


def test_the_days_left_out_do_not_count() -> None:
    """Seven days of 30, one of them paid without commissions."""
    facts = CommissionFacts(twelve_month_average=Decimal(780))
    request = _request(
        "4", facts, (SicknessEpisode("E", date(2026, 3, 2), date(2026, 3, 9)),)
    )
    request.weekly_hours = request.full_time_weekly_hours = None  # type: ignore[misc]
    left_out = frozenset({date(2026, 3, 9), date(2026, 3, 30)})

    assert paid_absence_commission(_COMMERCIO, request, _MARCH) == Decimal(210)
    assert paid_absence_commission(_COMMERCIO, request, _MARCH, left_out) == 180


def test_a_worker_without_commissions_holds_none() -> None:
    """The CCNL without the clause pays nothing for a day off."""
    request = _request(
        "2", CommissionFacts(twelve_month_average=Decimal(780)), (_FERIE, _MONTHS)
    )
    assert leave_commission(_COOPERATIVE, request, _MARCH) == 0
    assert paid_absence_commission(_COOPERATIVE, request, _MARCH) == 0
