"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 23 (p. 31), Art. 72 (p. 98)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice, FixedTerm
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_CCNL = "sanita-privata-aiop-aris"
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_notice_at_withdrawal_from_completed_apprenticeship() -> None:
    """Fifteen days of A at 90%: 1,467.45 x 0.90 x 13/12 x 15/30 = 715.38."""
    ended = date(2026, 3, 31)
    contract = Apprentice(
        months_elapsed=35,
        track="Apprendistato professionalizzante 36 mesi",
        training_ends_on=ended,
        hired_on_unemployment_benefit=False,
    )
    worker = Leaver(_CCNL, "A", date(2023, 4, 1), contract=contract)
    result = terminate(worker, date(2026, 3, 10), ended=ended)
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-15"
    assert due.inputs["unworked_days"] == "15"
    assert due.amount == Decimal("715.38")
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")
    # Art. 73: March 1,320.71, three thirteenth accruals 330.18, notice 715.38.
    assert tfr.inputs["base"] == Decimal("2366.27")


@pytest.mark.parametrize(
    ("term", "days", "amount"),
    [(date(2026, 4, 29), "4", "217.60"), (date(2028, 2, 29), "30", "1631.98")],
    ids=["four-blocks", "over-one-year"],
)
def test_fixed_term_notice_counts_contracted_days(
    term: date, days: str, amount: str
) -> None:
    """One day per 15 contracted days, capped at 30; 1,506.44 x 13/12 x days/30."""
    contract = FixedTerm(renewals=0, term_ends_on=term)
    worker = Leaver(_CCNL, "A1", date(2026, 3, 1), contract=contract)
    result = terminate(worker, date(2026, 3, 15))
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["unworked_days"] == days
    assert due.amount == Decimal(amount)
