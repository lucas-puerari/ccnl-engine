"""Ristorazione collettiva, the premio di risultato of a second-level agreement.

CCNL of 8 February 2018, art. 11 (PDF p. 27), general part: c. 1 leaves the
premio to "la contrattazione integrativa"; c. 4 "non sono utili ai fini di
alcun istituto legale e contrattuale".  The amount is the agreement's: a
``BonusEvent`` of the caller.

Level 4, March 2026, a premio of 500.00: 500.00 more of gross; it does not
enter the TFR base (500 / 13.5 = 37.04 would), which moves only by the 0.50% of
the INPS base the fund withholds, -2.50.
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

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")


def _march(*events: BonusEvent) -> PeriodResult:
    return regular_period(
        ccnl_id="pubblici-esercizi-fipe-angem-ristorazione-collettiva",
        month=3,
        events=events,
        prior_year=PriorYearTaxFacts(employment_income=Decimal(24000)),
    )


def _tfr(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is AccountKind.TFR_ACCRUAL
        ),
        Decimal(0),
    )


def test_the_premio_counts_for_no_other_institute() -> None:
    """Art. 11 c. 4: no TFR on it, the same 13th and 14th ratei."""
    plain = _march()
    paid = _march(
        BonusEvent(date(2026, 3, 10), Decimal(500), kind="productivity_bonus")
    )

    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert _tfr(paid) - _tfr(plain) == Decimal("-2.50")
    assert paid.extra_months == plain.extra_months
