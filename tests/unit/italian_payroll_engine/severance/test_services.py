"""The rules a TFR accrual reports."""

from __future__ import annotations

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.severance.services import tfr_rules


def test_the_additional_ivs_is_reported_where_the_sector_has_it() -> None:
    """L. 297/1982 art. 3: the accrual alone for a sector without it."""
    tfr = load_year_rules(2026, TaxSector.INDUSTRIA, 20).tfr
    deduction = tfr.additional_ivs
    assert deduction is not None

    assert tfr_rules("tax", tfr) == (
        ("tax:tfr", tfr.provenance),
        ("tax:tfr.additional_ivs", deduction.provenance),
    )
    without = tfr.model_copy(update={"additional_ivs": None})
    assert tfr_rules("tax", without) == (("tax:tfr", tfr.provenance),)
