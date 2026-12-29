"""Art. 85 p. 91 (2022) ended on 31 December 2024 (renewal p. 26)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        pytest.param(frozenset({"staggered_shift"}), Decimal("1.18"), id="staggered"),
        pytest.param(frozenset(), Decimal("1.18"), id="ordinary-squad"),
    ],
)
def test_staggered_shift_does_not_change_the_squad_rate(
    roles: frozenset[str], expected: Decimal
) -> None:
    """a1: 1.64% pays zero; ordinary squad: 1853.17 / 173 x 8 x .0138 = 1.18."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=new_hire(2026),
        roles=roles,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(
            ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(8), kind=ShiftKind.DAY),
        ),
    )
    assert (
        sum(
            (item.amount for item in result.pay_items if "_evt0" in item.item_id),
            Decimal(0),
        )
        == expected
    )


def test_historical_staggered_rate() -> None:
    """a1: before repeal, 8 x 1798.45 / 173 x .0164 = EUR 1.36."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    assert work.time_supplements is not None
    band = next(
        b for b in work.time_supplements.supplement_bands if b.code == "TESS_SCACCHI"
    )
    assert band.rate.value_at(date(2024, 12, 31)) == Decimal("0.0164")
    assert not band.rate.applies_on(date(2025, 1, 1))
