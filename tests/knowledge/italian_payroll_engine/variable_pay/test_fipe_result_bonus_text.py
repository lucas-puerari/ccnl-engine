"""Pubblici esercizi, the premio di risultato of a second-level agreement.

CCNL of 8 February 2018, art. 11 (PDF p. 27): c. 1 leaves the premio to
"la contrattazione integrativa"; c. 4 "Gli importi dei nuovi elementi
economici integrativi [...] sono variabili e non predeterminabili e non sono
utili ai fini di alcun istituto legale e contrattuale"; c. 5 gives them the
"particolare trattamento contributivo e fiscale previsto dalle normative
vigenti".  The amount is the agreement's: a ``BonusEvent`` of the caller.

Level 4, March 2026, a premio of 500.00:

- worker contributions of 9.7567% on it, 48.78; the substitute tax of 1% on
  500.00 - 48.78 = 451.22 is 4.51: the net rises by 446.71;
- it does not enter the TFR base (500 / 13.5 = 37.04 would): the TFR moves
  only by the 0.50% of the INPS base the fund withholds, -2.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem")


def _march(*events: BonusEvent) -> PeriodResult:
    return regular_period(
        ccnl_id="pubblici-esercizi-fipe-angem",
        month=3,
        events=events,
        prior_year=PriorYearTaxFacts(employment_income=Decimal(24000)),
    )


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


def test_the_premio_counts_for_no_other_institute() -> None:
    """500.00 more of gross; no TFR on it, the same 13th and 14th ratei."""
    plain = _march()
    paid = _march(
        BonusEvent(date(2026, 3, 10), Decimal(500), kind="productivity_bonus")
    )
    tfr = AccountKind.TFR_ACCRUAL
    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert _account(paid, tfr) - _account(plain, tfr) == Decimal("-2.50")
    assert paid.extra_months == plain.extra_months


def test_the_premio_takes_the_substitute_tax() -> None:
    """1% of 451.22 = 4.51, the ordinary tax unchanged, 446.71 more of net."""
    plain = _march()
    paid = _march(
        BonusEvent(date(2026, 3, 10), Decimal(500), kind="productivity_bonus")
    )
    ordinary = AccountKind.ORDINARY_TAX
    assert _account(paid, AccountKind.SUBSTITUTE_TAX) == Decimal("4.51")
    assert _account(paid, ordinary) == _account(plain, ordinary)
    assert paid.period_net - plain.period_net == Decimal("446.71")
