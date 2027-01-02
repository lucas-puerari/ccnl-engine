"""How much of the kept INAIL part the ferie of a run hold.

5.5 days of ferie left, 80 kept and 20 of the run: 100.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.insurer.services import (
    WithheldFerie,
    withheld_ferie,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

_LEFT = LeaveAccount((LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(66), Decimal(0)),))


def _withheld(
    kept: str | None,
    taken: str | None = None,
    *,
    closes: bool = False,
    account: LeaveAccount = _LEFT,
) -> WithheldFerie:
    events: tuple[LeaveTakenEvent, ...] = ()
    if taken is not None:
        events = (LeaveTakenEvent(date(2026, 8, 3), LeaveBucket.FERIE, Decimal(taken)),)
    opening = PeriodState(
        accrual=EmploymentAccrualState(
            leave=LeaveAccount(insurer_ferie=None if kept is None else Decimal(kept))
        )
    )
    ctx = settlement_context(
        month=8,
        ccnl_id="autoscuole-unasca",
        period=EmploymentPeriod(
            date(2020, 1, 1), date(2026, 8, 28) if closes else None
        ),
        opening_state=opening,
        events=events,
    )
    return withheld_ferie(ctx, Decimal(20), account)


@pytest.mark.parametrize(
    ("taken", "closes", "due", "kept"),
    [
        # 100 x 2 / (5.5 + 2) = 26.67.
        ("2", False, "26.67", "73.33"),
        # The end of the employment takes all that is kept.
        (None, True, "100", "0"),
        ("2", True, "100", "0"),
    ],
)
def test_the_ferie_taken_hold_their_share_of_the_part(
    taken: str | None, closes: bool, due: str, kept: str
) -> None:
    """The rest stays for the ferie left."""
    found = _withheld("80", taken, closes=closes)

    assert found.kept == Decimal(kept)
    assert [i.amount for i in found.withheld.items] == [Decimal(due)]
    assert [d.reason_code for d in found.withheld.decisions] == [
        "insurer_ferie_withheld"
    ]
    assert [d.rule for d in found.withheld.decisions] == [
        "ccnl/autoscuole-unasca:work_rules.insured_absence.injury.extra_months_withheld"
    ]


@pytest.mark.parametrize(
    ("balances", "opening_part", "due"),
    [
        ((), "80", "100"),
        # Two days taken against one accrued: one day overdrawn.
        (
            (LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(12), Decimal(24)),),
            "80",
            "100",
        ),
        # A caller-built opening state can carry a fraction of a cent.
        ((), "80.004", "100.004"),
    ],
    ids=["empty", "overdrawn", "no_rounding_of_the_last_part"],
)
def test_ferie_taken_with_none_left_hold_the_whole_part(
    balances: tuple[LeaveBalance, ...], opening_part: str, due: str
) -> None:
    """Take all of the opening part and the 20 from this run, with no remainder."""
    found = _withheld(opening_part, "2", account=replace(_LEFT, balances=balances))

    assert found.kept == Decimal(0)
    assert [i.amount for i in found.withheld.items] == [Decimal(due)]


def test_without_ferie_taken_the_part_grows() -> None:
    """80 and the 20 of the run are kept."""
    found = _withheld("80")

    assert found.kept == Decimal(100)
    assert found.withheld.items == ()


@pytest.mark.parametrize(
    ("taken", "closes", "codes"),
    [
        ("2", False, ["insurer_ferie_unknown"]),
        (None, True, ["insurer_ferie_unknown"]),
        (None, False, []),
    ],
    ids=["ferie_taken", "closing", "neither"],
)
def test_an_unknown_part_is_named_when_it_would_be_withheld(
    taken: str | None, closes: bool, codes: list[str]
) -> None:
    """It stays unknown either way, and the run is not blocked."""
    found = _withheld(None, taken, closes=closes)

    assert found.kept is None
    assert found.withheld.items == ()
    assert [(i.code, i.blocks) for i in found.withheld.issues] == [
        (code, False) for code in codes
    ]
