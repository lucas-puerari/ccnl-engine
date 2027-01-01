"""Operai and impiegati of the Edilizia cooperative CCNL (ANCPL).

CCNL text of 9 February 2000 and renewal of 24 June 2008.  The operai are
paid by the hour (Art. 51: the monthly elements over 173), with the 4.95%
riposi annui of Art. 46 bis in cash and the 18.5% of Art. 58 accrued with the
Cassa Edile, 14.2% of the base withheld from the net (Allegato C); both on
the paga base and the ex contingenza (Art. 64 point 3), not on the EDR.  The
impiegati are paid 14 months (Art. 96 and 97), the operai 12.

Level 3, March 2026: minimo 1,445.31, contingenza 519.54, EDR 10.33.  An
operaio of 173 hours: base of the percentages 1,445.31 + 519.54 = 1,964.85,
riposi 97.26, Cassa Edile 363.50, accrual 279.01.  Night work of 10 hours:
operaio 28% (Art. 59, 2008) 1,964.85 / 173 x 0.28 x 10 = 31.80; impiegato
level 6 34% (Art. 90) (2,043.34 + 530.98) / 173 x 0.34 x 10 = 50.59.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import (
    with_category_months,
)
from italian_payroll_engine.inputs import (
    WorkerCategory,
)

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("edilizia-cooperative-ancpl"),
]

_CCNL = "edilizia-cooperative-ancpl"


@pytest.mark.parametrize(
    ("category", "months"),
    [
        (WorkerCategory.OPERAIO, Decimal(12)),
        (WorkerCategory.IMPIEGATO, Decimal(14)),
        (WorkerCategory.QUADRO, Decimal(14)),
        (None, Decimal(14)),
    ],
    ids=["operaio", "impiegato", "quadro", "not_stated"],
)
def test_monthly_payments_by_category(
    category: WorkerCategory | None, months: Decimal
) -> None:
    """Tredicesima and premio annuo for the impiegati; the operai via the Cassa."""
    ccnl = with_category_months(load_ccnl(_CCNL), category)

    assert ccnl.parameters.additional_months.value_at(date(2026, 3, 1)) == months
