"""2013 art. 127, PDF p. 85: normal net monthly pay is advanced.

Level 4 in April 2026 has EUR 1,468.88 normal monthly pay. Four payable
days of absence deduct 1468.88 x 4 / 26 = EUR 225.98. The three-day
carenza pays 1468.88 x 3 / 26 = EUR 169.49. INAIL pays one day of
(1468.88 / 173) x (40 / 6) x (14 / 12) x 60% = EUR 39.62.
The employer tops up the remaining day to the normal net daily wage.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_the_employer_advances_the_whole_net_injury_pay() -> None:
    """The injury carenza is whole and the INAIL share is advanced."""
    rules = load_ccnl("vigilanza-privata-assiv").work_rules
    assert rules is not None
    assert rules.insured_absence is not None
    injury = rules.insured_absence.injury
    assert injury is not None
    assert (
        injury.carenza_rate,
        injury.integration_rate,
        injury.net_basis,
        injury.advanced,
    ) == (Decimal(1), Decimal(1), True, True)
    result = run(
        "regular",
        4,
        ccnl="vigilanza-privata-assiv",
        events=(WorkInjuryEvent(date(2026, 4, 6), date(2026, 4, 10)),),
        employment={"level_code": "4", "category": WorkerCategory.IMPIEGATO},
    )
    amounts = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}
    assert [amounts[name] for name in ("abs", "crnz", "inail")] == [
        Decimal("225.98"),
        Decimal("169.49"),
        Decimal("39.62"),
    ]
    assert amounts["intg"] > 0
