"""Identity errors identify the mismatched data file and value."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.sector import loaders
from italian_payroll_engine.sector.loaders import _check_identity
from italian_payroll_engine.sector.raw.loaders import read_tax_rules_raw


def test_year_mismatch_reports_actual_and_requested_year() -> None:
    """The error names the file and both years when the year differs."""
    sector = TaxSector.TERZIARIO
    expected = (
        f"tax-2026-{sector.value}.json year=2025 does not match requested year=2026"
    )
    with pytest.raises(DataIntegrityError) as error:
        _check_identity("tax", {"year": 2025, "sector": sector.value}, 2026, sector)
    assert str(error.value) == expected


def test_sector_mismatch_reports_actual_and_requested_sector() -> None:
    """The error names the file and both sectors when the sector differs."""
    sector = TaxSector.TERZIARIO
    expected = (
        f"inps-2026-{sector.value}.json sector='other' "
        f"does not match requested sector={sector.value!r}"
    )
    with pytest.raises(DataIntegrityError) as error:
        _check_identity("inps", {"year": 2026, "sector": "other"}, 2026, sector)
    assert str(error.value) == expected


def test_clearing_the_rules_reads_the_files_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A TFR divisor changed in the file shows only after the clearing."""
    sector = TaxSector.TERZIARIO
    read = read_tax_rules_raw

    def changed(year: int, of: TaxSector) -> dict[str, Any]:
        raw = read(year, of)
        return raw | {"tfr": raw["tfr"] | {"accrual_divisor": "12"}}

    loaders._clear_year_rules()
    before = loaders.load_year_rules(2026, sector, 50).tfr.accrual_divisor
    monkeypatch.setattr(loaders, "read_tax_rules_raw", changed)
    try:
        loaders._clear_year_rules()
        after = loaders.load_year_rules(2026, sector, 50).tfr.accrual_divisor
    finally:
        monkeypatch.undo()
        loaders._clear_year_rules()
    # Art. 2120 c.c. divides the yearly pay by 13.5; the patched file says 12.
    assert (before, after) == (Decimal("13.5"), Decimal(12))
