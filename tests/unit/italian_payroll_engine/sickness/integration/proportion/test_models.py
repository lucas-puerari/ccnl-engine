"""Direct checks of short-contract sickness band proportions."""

from __future__ import annotations

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.comporto.prolonged.models import (
    ProlongedBand,
    ProlongedComporto,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.proportion.models import (
    ContractProportion,
)

_PROPORTION = ContractProportion(
    months_until=23,
    whole_months=24,
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING, note="test"),
)


@pytest.mark.parametrize(
    ("days", "months", "expected"), [(0, 7, 0), (24, 7, 7), (25, 7, 8), (95, 7, 28)]
)
def test_any_fraction_of_a_day_counts_whole(
    days: int, months: int, expected: int
) -> None:
    """Use the whole-days denominator, not the eligibility threshold."""
    assert _PROPORTION.days(days, months) == expected


def test_both_ordinary_entitlements_are_scaled() -> None:
    """95 and 181 over 24 months become 28 and 53 after seven months."""
    band = SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=95,
        comporto_days=181,
        window_months=12,
        pay_window_months=6,
    )
    found = _PROPORTION.band(band, 7)
    assert found == SicknessSeniorityBand(
        seniority_months_from=0,
        full_pay_days=28,
        comporto_days=53,
        window_months=12,
        pay_window_months=6,
    )
    assert (band.full_pay_days, band.comporto_days) == (95, 181)


@pytest.mark.parametrize("exists", [False, True])
def test_only_the_first_prolonged_band_is_scaled(*, exists: bool) -> None:
    """302 x 7/24 rounds up to 89; the other terms are untouched."""
    first = ProlongedBand(seniority_months_from=0, comporto_days=302, full_pay_days=95)
    later = ProlongedBand(seniority_months_from=36, comporto_days=500)
    prolonged = ProlongedComporto(
        bands=(first, later), long_illness_days=60, single_return_days=15
    )
    found = _PROPORTION.prolonged(prolonged if exists else None, 7)
    if exists:
        assert found == ProlongedComporto(
            bands=(
                ProlongedBand(
                    seniority_months_from=0, comporto_days=89, full_pay_days=95
                ),
            ),
            long_illness_days=60,
            single_return_days=15,
        )
        assert prolonged.bands == (first, later)
    else:
        assert found is None
