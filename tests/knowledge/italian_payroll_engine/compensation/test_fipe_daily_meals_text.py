"""Pubblici esercizi, the daily meals the employer gives its staff.

CCNL of 8 February 2018, art. 151 (PDF p. 114): the pubblici esercizi
"provvederanno alla somministrazione di pasti giornalieri ai propri
dipendenti, alle condizioni specificate nell'allegato C".  Allegato C (PDF
p. 201): "fino a due pasti giornalieri"; c. 2 the workers who take them pay
the price of each meal, withheld from the pay, 1.65 from 2021; c. 3 the
supply "non è valutabile ai fini contrattuali ed assicurativi".

22 days with two meals each: 44 x 1.65 = 72.60 off the net pay.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import BoardTakenEvent
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem")


def _march(*events: BoardTakenEvent) -> PeriodResult:
    return regular_period(
        ccnl_id="pubblici-esercizi-fipe-angem", month=3, events=events
    )


def _entries(result: PeriodResult) -> dict[AccountKind, Decimal]:
    totals: dict[AccountKind, Decimal] = {}
    for entry in result.ledger_entries:
        totals[entry.account] = totals.get(entry.account, Decimal(0)) + entry.amount
    return totals


def test_two_meals_a_day_come_off_the_net_alone() -> None:
    """72.60 withheld; pay, contributions, tax and TFR stay as they were."""
    plain = _march()
    fed = _march(BoardTakenEvent(date(2026, 3, 10), meals=44))
    withheld = AccountKind.PERSONAL_WITHHOLDINGS
    assert _entries(fed) == _entries(plain) | {withheld: Decimal("72.60")}
    assert plain.period_net - fed.period_net == Decimal("72.60")


def test_a_worker_who_opted_out_pays_no_meal() -> None:
    """Allegato C c. 2: "In tal caso non sarà effettuata la trattenuta"."""
    assert AccountKind.PERSONAL_WITHHOLDINGS not in _entries(_march())
