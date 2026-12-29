"""Signed base Art. 58, PDF p. 88; Art. 56, PDF p. 86.

Death transfers the unworked dismissal notice indemnity and TFR to the
beneficiaries. At level F with less than five years the notice is one month.
In January 2026 its minimum is EUR 2,021.12, plus EUR 37 monthly result
substitute under Art. 24, and one twelfth for the thirteenth under Art. 25:
(2021.12 + 37) * 13 / 12 = EUR 2,229.63. This is separate from TFR.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_death_pays_full_notice_indemnity_and_separate_tfr() -> None:
    """Death carries one month's F-level notice, not zero or resignation's."""
    worker = Leaver("gomma-plastica-federazione-gomma-plastica", "F", date(2025, 12, 1))
    result = terminate(worker, date(2026, 1, 31), TerminationCause.DEATH)
    assert decision(result, "notice_indemnity_due").amount == Decimal("2229.63")
    assert any(
        item.item_id.startswith("tfr_") and item.amount > 0 for item in result.pay_items
    )
