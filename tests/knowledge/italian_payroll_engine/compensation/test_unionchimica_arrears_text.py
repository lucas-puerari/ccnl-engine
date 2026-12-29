"""Chimica affini PMI, renewal of 23 February 2026, PDF p. 19: January and February.

"Qualora entro il mese di febbraio 2026 non fossero già stati adempiuti gli obblighi
retributivi relativi ai mesi di gennaio e febbraio, il riconoscimento degli aumenti
contrattuali potranno essere corrisposti con la retribuzione del mese marzo 2026.
Per quanto concerne il solo l'aumento relativo al mese di gennaio 2026 tale aumento
non sarà utile per il ricalcolo degli istituti diretti già liquidati nel suddetto
mese."

Level D (table of p. 18): 2,206.00 at 31 December 2025 and 61.00 from 1 January 2026,
2,267.00.  Paid in March, two months are 122.00: income of the year, in the INPS base
(9.49% of the worker, 11.58) and in the base of the TFR (122.00 / 13.5, less the
0.50%: 8.43).  The caller states the sum, with the hours of February at the new rate
if any were paid, and none of January.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import ArrearsEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CENT = Decimal("0.01")
_ID = "chimica-affini-pmi-unionchimica"


def _sum(result: PeriodResult, account: AccountKind) -> Decimal:
    entries = (e for e in result.ledger_entries if e.account == account)
    return sum((e.amount for e in entries), Decimal(0))


def test_the_two_months_paid_in_march() -> None:
    """On top of the new minimo of March, the ordinary pay of the year."""
    arrears = ArrearsEvent(
        date(2026, 3, 27), Decimal("122.00"), reference_period=PeriodId(2026, 1)
    )
    march, plain = run(3, arrears, ccnl=_ID, level="D"), run(3, ccnl=_ID, level="D")

    def adds(account: AccountKind) -> Decimal:
        return _sum(march, account) - _sum(plain, account)

    (minimo,) = [i for i in march.pay_items if i.item_id.startswith("base_salary")]
    assert minimo.amount == Decimal("2267.00")
    assert march.period_gross - plain.period_gross == Decimal("122.00")
    assert adds(AccountKind.SEPARATE_TAX) == 0
    assert abs(adds(AccountKind.EMPLOYEE_CONTRIBUTIONS) - Decimal("11.58")) <= _CENT
    assert abs(adds(AccountKind.TFR_ACCRUAL) - Decimal("8.43")) <= _CENT
    assert not [i for i in march.issues if i.code.startswith("arrears")]
