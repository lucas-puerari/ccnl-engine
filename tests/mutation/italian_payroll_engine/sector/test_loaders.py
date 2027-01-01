"""Identity errors identify the mismatched data file and value."""

from __future__ import annotations

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.sector.loaders import _check_identity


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
