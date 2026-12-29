"""Turismo (Federalberghi), the premio di risultato of a second-level agreement.

Renewal of 5 July 2024, art. 11 (PDF pp. 8-9, read on the page images): c. 1
leaves the premio to "la contrattazione integrativa"; c. 4 "Gli importi dei
nuovi elementi economici integrativi [...] sono variabili e non
predeterminabili e non sono utili ai fini di alcun istituto legale e
contrattuale"; c. 5 gives them the "particolare trattamento contributivo e
fiscale" of L. 208/2015 art. 1 cc. 182 ff.  The amount is the agreement's: a
``BonusEvent`` of the caller.

Level 4, June 2026, 1695.69 and a premio of 500.00:

- the worker's contributions go from 165.47 to 214.26, 48.79 more; the
  substitute tax of 1% on 500.00 - 48.79 = 451.21 is 4.51: the net rises by
  446.70 (446.71 in the small hotels, on 1688.98: a cent of rounding);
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

pytestmark = pytest.mark.parametrize(
    "ccnl", ["turismo-federalberghi", "turismo-federalberghi-alberghi-minori"]
)

_PREMIO = BonusEvent(date(2026, 6, 10), Decimal(500), kind="productivity_bonus")


def _june(ccnl: str, *events: BonusEvent) -> PeriodResult:
    return regular_period(
        ccnl_id=ccnl,
        month=6,
        events=events,
        prior_year=PriorYearTaxFacts(employment_income=Decimal(24000)),
    )


def _account(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


def test_the_premio_counts_for_no_other_institute(ccnl: str) -> None:
    """500.00 more of gross; no TFR on it, the same 13th and 14th ratei."""
    plain, paid = _june(ccnl), _june(ccnl, _PREMIO)
    tfr = AccountKind.TFR_ACCRUAL

    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert _account(paid, tfr) - _account(plain, tfr) == Decimal("-2.50")
    assert paid.extra_months == plain.extra_months


def test_the_premio_takes_the_substitute_tax(ccnl: str) -> None:
    """1% of 451.21 = 4.51, the ordinary tax unchanged, 446.70 more of net."""
    more = "446.71" if ccnl.endswith("minori") else "446.70"
    plain, paid = _june(ccnl), _june(ccnl, _PREMIO)
    ordinary = AccountKind.ORDINARY_TAX

    assert _account(paid, AccountKind.SUBSTITUTE_TAX) == Decimal("4.51")
    assert _account(paid, ordinary) == _account(plain, ordinary)
    assert paid.period_net - plain.period_net == Decimal(more)
