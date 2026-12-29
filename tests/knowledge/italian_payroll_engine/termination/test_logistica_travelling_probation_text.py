"""Logistica art. 5: the end of a driver's employment in the probation.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 16.  C. 4: either party
may end it "in qualsiasi momento, senza preavviso, né diritto alla relativa
indennità sostitutiva".  C. 5: "la retribuzione sarà corrisposta per il solo
periodo di servizio prestato".  C. 6 pays to the half or to the end of the
month "all'impiegato", which a driver is not.

Level B3 in March 2026, 1,970.37 of minimo, hired on 1 February.  The month has
22 Mondays to Fridays; an end on Tuesday 10 leaves seven of them:
1,970.37 x 7/22 = 626.94, not the ten to the 15th.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    "cause",
    [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION],
    ids=["dismissal", "resignation"],
)
def test_the_probation_ends_without_notice_and_pays_the_days(
    cause: TerminationCause,
) -> None:
    """No notice either way, and the seven days employed."""
    result = terminate(
        Leaver(
            "logistica-trasporto-confetra-viaggiante",
            "B3",
            date(2026, 2, 1),
            legacy_section=False,
        ),
        date(2026, 3, 10),
        cause,
        probation_until=date(2026, 5, 31),
    )
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary"))

    assert decision(result, "notice_not_owed_in_probation").amount == 0
    assert not [i for i in result.pay_items if "notice" in i.item_id]
    assert base.amount == Decimal("626.94")
