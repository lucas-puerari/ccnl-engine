"""Assaeroporti art. G38: twenty days for each year of service.

"giorni 20 per ogni anno di anzianità, con un minimo di 2 mesi ed un
massimo di 8 mesi per i livelli 1S, 1, 2A e 2B [...] L'anno di anzianità
non compiuto verrà conteggiato per dodicesimi, computandosi come mese
intero la frazione di mese pari a superiore ai 15 giorni."
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    TerminationCause,
)
from tests.integration.italian_payroll_engine.termination.notice.test_handlers import (
    _march,
)


@pytest.mark.parametrize(
    ("level", "category", "amount"),
    [
        ("5", WorkerCategory.IMPIEGATO, "2045.84"),  # one month
        ("1S", WorkerCategory.QUADRO, "5932.45"),  # two months
    ],
)
def test_the_minimum_of_fourteen_months_of_service(
    level: str, category: WorkerCategory, amount: str
) -> None:
    """Fourteen months are 24 days, rounded up: the minimum, from 16 March.

    The EDR is not in the pay of the indemnity (art. G22).
    """
    decisions, _ = _march(
        "trasporto-aereo-assaeroporti",
        level,
        category,
        TerminationCause.DISMISSAL,
        date(2026, 3, 2),
        date(2026, 3, 2),
    )

    assert decisions[0] == ("notice_indemnity_due", Decimal(amount))
