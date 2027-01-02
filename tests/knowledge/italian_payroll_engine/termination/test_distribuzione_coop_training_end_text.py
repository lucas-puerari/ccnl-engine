"""Distribuzione cooperativa art. 71 (CNEL 183889, p. 39): the end of training.

"un preavviso scritto pari a 30 giorni decorrente della scadenza del periodo di
formazione"; without it, the indemnity of the agreement.  Art. 201: the pay of
the period with the twelfths of the 13th and the 14th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.distribuzione_coop_cases import CCNL
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    terminate,
)


@pytest.mark.census("distribuzione-cooperativa-ancc")
def test_thirty_days_at_the_end_of_an_apprenticeship() -> None:
    """To level 4, paid as level 5: 1,641.48 x 14 / 12 = 1,915.06, a month."""
    end = date(2026, 3, 31)
    worker = Leaver(
        CCNL,
        "4",
        date(2023, 4, 1),
        WorkerCategory.IMPIEGATO,
        apprentice_until(end),
    )

    notice = decision(terminate(worker, end), "notice_indemnity_due")

    assert notice.amount == Decimal("1915.06")
