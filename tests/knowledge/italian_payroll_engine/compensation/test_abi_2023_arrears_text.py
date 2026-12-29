"""Renewal 23 November 2023, art. 20, signed PDF p. 41, CNEL 173022.

"Gli aumenti mensili per il periodo intercorrente tra il 1° luglio 2023 e
il 30 novembre 2023 vengono riconosciuti sotto forma di importo “una tantum”".
The 3A1 table says "966,60"; it is "sterilizzato ai fini degli istituti
contrattuali, tranne che per il trattamento di fine rapporto". The article
specifies neither a payment month nor an allocation among instalments. The
employer must supply the actual settlement date and paid-service share.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ArrearsEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("bancari-abi")


def test_2023_full_service_arrears_on_the_employers_settlement_date() -> None:
    """The signed 3A1 table gives 966.60, separate from the monthly minimo."""
    month = 3  # Example delayed settlement chosen by caller, not prescribed by art. 20.
    arrears = ArrearsEvent(
        date(2026, month, 27), Decimal("966.60"), reference_period=PeriodId(2023, 7)
    )
    with_arrears = run(
        month,
        arrears,
        ccnl="bancari-abi",
        level="3A1",
        year=2026,
        category=WorkerCategory.IMPIEGATO,
        hired=date(2020, 1, 1),
    )
    without = run(
        month,
        ccnl="bancari-abi",
        level="3A1",
        year=2026,
        category=WorkerCategory.IMPIEGATO,
        hired=date(2020, 1, 1),
    )
    assert with_arrears.period_gross - without.period_gross == Decimal("966.60")
    assert sum(
        entry.amount
        for entry in with_arrears.ledger_entries
        if entry.account == AccountKind.TFR_ACCRUAL
    ) > sum(
        entry.amount
        for entry in without.ledger_entries
        if entry.account == AccountKind.TFR_ACCRUAL
    )
