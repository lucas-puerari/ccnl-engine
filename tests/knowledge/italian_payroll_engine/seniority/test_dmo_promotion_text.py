"""DMO art. 188 c. 3: the scatti after a promotion.

Testo Unico of 29 September 2025, PDF p. 57: "In occasione del nuovo scatto,
l'importo degli scatti maturati successivamente al 1° luglio 1973 è calcolato in
base ai valori indicati nella tabella di cui al presente articolo senza liquidazione
di arretrati".  Two scatti of a level IV hired on 1 January 2020 and promoted to III
on 1 January 2026 stay at 20.66 each, 41.32, until the third.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


@pytest.mark.census("dmo-federdistribuzione")
def test_the_scatti_matured_keep_the_former_level() -> None:
    """41.32 and not the 43.90 of level III."""
    promoted = commercio_run(
        ccnl_id="dmo-federdistribuzione",
        level_code="III",
        seniority=SeniorityFact(
            0,
            date(2020, 1, 1),
            SenioritySource.EMPLOYER_RECORDS,
            promotion=SeniorityPromotion(date(2026, 1, 1), "IV"),
        ),
    )

    assert amounts(promoted, "seniority_") == [Decimal("41.32")]
