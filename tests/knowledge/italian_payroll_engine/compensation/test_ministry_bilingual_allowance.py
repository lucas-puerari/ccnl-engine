"""Check the Ministry certificate bands against the signed increases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.period.services import bundled_repository
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-centrali-aran")


@pytest.mark.parametrize("band", ["c1", "b2", "b1", "a2"])
@pytest.mark.parametrize(
    ("year", "amounts"),
    [
        (2022, ("244.54", "203.98", "163.43", "146.84")),
        (2024, ("260.54", "219.98", "179.43", "162.84")),
        (2027, ("276.54", "235.98", "195.43", "178.84")),
    ],
    ids=["2022", "2024", "2027"],
)
def test_ministry_allowance(year: int, amounts: tuple[str, ...], band: str) -> None:
    """The dated band rate pays for only twelve months."""
    agreement = bundled_repository().load_ccnl("funzioni-centrali-aran")
    level = agreement.level_by_code("ASSISTENTI")
    allowance = next(
        row
        for row in level.fixed_allowances
        if row.role == f"bilingual_ministry_{band}"
    )
    index = ("c1", "b2", "b1", "a2").index(band)
    assert allowance.monthly.value_at(date(year, 1, 1)) == Decimal(amounts[index])
    assert allowance.months_per_year == 12


@pytest.mark.parametrize("extra", [False, True], ids=["month", "thirteenth"])
def test_payslip_pays_the_band_twelve_times(*, extra: bool) -> None:
    """c209278 Table 8, p. 60: 260.54 a month "per 12 mensilità"."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12) if extra else None,
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
        roles=frozenset({"bilingual_ministry_c1"}),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.startswith("allowance_")]
    assert paid == ([] if extra else [Decimal("260.54")])
