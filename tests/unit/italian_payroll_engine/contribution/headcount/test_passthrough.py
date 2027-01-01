"""The resolved INPS rates keep every block the headcount does not select."""

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.headcount.models import InpsRawRates
from italian_payroll_engine.contribution.headcount.rules import _resolve_inps
from italian_payroll_engine.contribution.rate.models import InpsRates
from italian_payroll_engine.sector.loaders import _raw_rules

#: Fields copied unchanged from the raw block: same name on both models.
_PASSTHROUGH = sorted(set(InpsRawRates.model_fields) & set(InpsRates.model_fields))


#: The sectors with INPS rates by headcount; domestic work has its own model.
_WITH_INPS = [s for s in TaxSector if _raw_rules(2026, s)[0].inps is not None]


@pytest.mark.parametrize("sector", _WITH_INPS)
def test_every_shared_field_is_copied_unchanged(sector: TaxSector) -> None:
    """Ceiling, zones, funds, FPLS and the rest ride through the tiers."""
    raw = _raw_rules(2026, sector)[0]
    assert raw.inps is not None
    rates = _resolve_inps(raw.inps, 20, raw.apprentice)
    assert rates is not None
    for field in _PASSTHROUGH:
        assert getattr(rates, field) == getattr(raw.inps, field), field


def test_the_spettacolo_rates_keep_the_fpls_block() -> None:
    """The FPLS bands reach the resolved rates of the spettacolo sector."""
    raw = _raw_rules(2026, TaxSector.SPETTACOLO)[0]
    assert raw.inps is not None
    rates = _resolve_inps(raw.inps, 20, raw.apprentice)
    assert rates is not None
    assert rates.fpls is not None
    assert rates.fpls == raw.inps.fpls


def test_only_domestic_work_has_no_inps_rates_by_headcount() -> None:
    """Domestic work states its contributions by the hour instead."""
    without = [s for s in TaxSector if s not in _WITH_INPS]
    assert without == [TaxSector.LAVORO_DOMESTICO]
    raw = _raw_rules(2026, TaxSector.LAVORO_DOMESTICO)[0]
    assert raw.domestic_contributions is not None
