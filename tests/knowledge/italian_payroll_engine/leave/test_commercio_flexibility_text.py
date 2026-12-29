"""Commercio, permits of the flexible working time (arts. 140-145, 2026 text).

PDF pp. 174-176.  Art. 140: up to 44 hours a week for 16 weeks, only the
hours given back.  Art. 141: up to 48 hours for 16 weeks, "un incremento del
monte ore annuo dei permessi retribuiti di cui all'art. 161 pari a 45 minuti
per ciascuna settimana di superamento dell'orario normale settimanale".
Art. 142: 45 minutes up to 44 hours for 24 weeks (point 1), 70 up to 48 for
24 (point 2).  Not taken, they follow art. 161: "non oltre il 30 giugno
dell'anno successivo".

A worker of level 4 in four weeks of 46 hours under art. 142 point 2 earns
4 x 70 / 60 = 4.67 hours; the week is paid as the normal one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import FlexibilityWeekEvent
from italian_payroll_engine.leave.flexibility.services import (
    flexibility_premiums,
    payout_month,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("commercio-confcommercio")


def _run(
    hours: str, programme: str | None, weeks: int | None, times: int = 1
) -> PeriodResult:
    limit = None if programme is None else Decimal(programme)
    days = (5, 12, 19, 26)[:times]
    return regular_period(
        events=tuple(
            FlexibilityWeekEvent(date(2026, 1, day), Decimal(hours), limit, weeks)
            for day in days
        )
    )


def _credited(result: PeriodResult) -> Decimal:
    """Return the hours credited to the flexibility bucket.

    Returns:
        The hours, to the cent.
    """
    twelfths = sum(
        Decimal(b.accrued_twelfths)
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FLESSIBILITA
    )
    return (Decimal(twelfths) / 12).quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    ("hours", "programme", "weeks", "permit"),
    [
        ("44", "44", 16, "0"),
        ("44", "44", 24, "0.75"),
        ("46", "48", 16, "0.75"),
        ("46", "48", 24, "1.17"),
        ("42", "48", 24, "1.17"),
        ("40", "48", 24, "0"),
    ],
    ids=["art-140", "142-1", "141", "142-2", "short-week", "normal-week"],
)
def test_the_permit_of_each_programme(
    hours: str, programme: str, weeks: int, permit: str
) -> None:
    """None, 45 minutes, 45 minutes and 70 minutes."""
    result = _run(hours, programme, weeks)
    assert _credited(result) == Decimal(permit)
    assert not [i for i in result.issues if i.code.startswith("flexibility")]


def test_the_weeks_add_up_and_change_no_pay() -> None:
    """Four weeks: 4 x 70 / 60 = 4.67 hours; the pay of the month is the same."""
    result = _run("46", "48", 24, times=4)
    assert _credited(result) == Decimal("4.67")
    assert result.pay_items == regular_period().pay_items


@pytest.mark.parametrize(
    ("hours", "programme", "weeks", "permit", "asked"),
    [
        ("44", None, None, "0", ("programme_hours", "programme_weeks")),
        ("46", None, None, "0.75", ("programme_weeks",)),
        ("46", "48", None, "0.75", ("programme_weeks",)),
        ("44", None, 24, "0.75", ("programme_hours",)),
    ],
)
def test_an_unstated_programme_has_a_notice(
    hours: str,
    programme: str | None,
    weeks: int | None,
    permit: str,
    asked: tuple[str, ...],
) -> None:
    """The least of the programmes is credited, the facts missing are named."""
    result = _run(hours, programme, weeks)
    assert _credited(result) == Decimal(permit)
    (issue,) = (i for i in result.issues if i.code == "flexibility_programme_unstated")
    assert issue.blocks is False
    named = " and ".join(f"FlexibilityWeekEvent.{a}" for a in asked)
    assert issue.message.endswith(f": state {named}")


def test_what_is_left_is_paid_in_june() -> None:
    """The permits of 2026 are paid in June 2027, without a premium."""
    ccnl = load_ccnl("commercio-confcommercio")
    rules = present(present(ccnl.work_rules).leave_rules)
    flex = present(rules.flexibility)
    assert flexibility_premiums(ccnl, rules, date(2027, 6, 1)) == {}
    assert flex.programme_month(None) == 1
    assert payout_month(2026, 1, flex.payout_months_after) == (2027, 6)
