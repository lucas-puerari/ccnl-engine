"""Area Sanità Art. 13: written delegation, one deduction per month."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.parametrize(
    "agreement",
    [
        "dirigenza-sanitaria-area-sanita-aran",
        "dirigenza-sanitaria-medico-veterinaria-aran",
    ],
)
@pytest.mark.parametrize(
    ("run", "start", "amount"),
    [
        pytest.param(
            PayrollRun.regular(2026, 12), date(2026, 12, 1), "15.00", id="effective"
        ),
        pytest.param(
            PayrollRun.regular(2026, 12), date(2027, 1, 1), "0", id="not-yet-effective"
        ),
        pytest.param(PayrollRun.regular(2026, 12), None, "0", id="no-delegation"),
        pytest.param(
            PayrollRun.thirteenth(2026, 12),
            date(2026, 12, 1),
            "0",
            id="no-second-charge",
        ),
    ],
)
def test_only_the_effective_monthly_delegation_withholds_dues(
    agreement: str,
    run: PayrollRun,
    start: date | None,
    amount: str,
) -> None:
    """A 15-euro delegation leaves EUR 15 less regular net and no extra charge."""
    result = commercio_run(
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        month=12,
        run=run,
        union_dues_from=start,
        union_dues_amount=Decimal("15.00") if start else None,
    )
    actual = sum(
        entry.amount
        for entry in result.ledger_entries
        if entry.source_item_id.startswith("union_dues_")
    )
    assert actual == Decimal(amount)
