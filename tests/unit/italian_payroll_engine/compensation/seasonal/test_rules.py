"""The band of an engagement and the order of the seasonal bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.seasonal.models import (
    SeasonalBand,
    SeasonalSupplement,
)
from italian_payroll_engine.compensation.seasonal.rules import (
    SEASONAL_SUPPLEMENT,
    _element,
    engagement_rate,
    seasonal_worker,
)
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.inputs import (
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_RULE = SeasonalSupplement(
    bands=(
        SeasonalBand(up_to_months=1, rate=Decimal("0.20")),
        SeasonalBand(up_to_months=2, rate=Decimal("0.15")),
        SeasonalBand(rate=Decimal("0.08")),
    ),
    provenance=_SOURCE,
)


@pytest.mark.parametrize(
    ("hired", "term", "rate"),
    [
        (date(2026, 7, 1), date(2026, 7, 31), "0.20"),
        (date(2026, 7, 1), date(2026, 8, 1), "0.15"),
        (date(2026, 7, 15), date(2026, 8, 14), "0.20"),
        (date(2026, 7, 15), date(2026, 9, 14), "0.15"),
        (date(2026, 7, 15), date(2026, 9, 15), "0.08"),
        (date(2026, 1, 31), date(2026, 2, 27), "0.20"),
    ],
    ids=["one-month", "a-day-more", "mid-month", "two-months", "past-two", "february"],
)
def test_the_band_of_the_engagement(hired: date, term: date, rate: str) -> None:
    """A calendar month from the hire; a part of a month takes the next band."""
    assert engagement_rate(_RULE, hired, term) == Decimal(rate)


@pytest.mark.parametrize(
    "ceilings",
    [(1, 2), (2, 1, None), (1, None, None), (1, 1, None)],
    ids=["no-open-end", "decreasing", "two-open", "repeated"],
)
def test_bands_grow_to_an_open_end(ceilings: tuple[int | None, ...]) -> None:
    """Growing ceilings, the last open-ended, else the rule is refused."""
    bands = tuple(SeasonalBand(up_to_months=c, rate=Decimal("0.1")) for c in ceilings)
    with pytest.raises(ValidationError, match="seasonal bands"):
        SeasonalSupplement(bands=bands, provenance=_SOURCE)


@pytest.mark.parametrize(
    ("rate", "description"),
    [
        ("0.20", "Seasonal fixed-term supplement (20%)"),
        ("0.08", "Seasonal fixed-term supplement (8%)"),
    ],
    ids=["20", "8"],
)
def test_the_element_names_its_rate(rate: str, description: str) -> None:
    """The element carries the amount and names the rate of its band."""
    element = _element(Decimal("1.50"), Decimal(rate))

    assert (element.code, element.description) == (SEASONAL_SUPPLEMENT, description)
    assert element.monthly.value_at(date(2026, 7, 1)) == Decimal("1.50")


@pytest.mark.parametrize(
    ("contract", "options", "expected"),
    [
        (FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL), "seasonal", True),
        (FixedTerm(naspi_exclusion=NaspiExclusion.SEASONAL), "ordinary", False),
        (FixedTerm(naspi_exclusion=NaspiExclusion.REPLACEMENT), "seasonal", False),
        (FixedTerm(), "seasonal", False),
        (Permanent(), "seasonal", False),
    ],
    ids=["seasonal", "ordinary-business", "replacement", "not-stated", "permanent"],
)
def test_a_seasonal_worker_of_a_seasonal_business(
    contract: FixedTerm | Permanent, options: str, *, expected: bool
) -> None:
    """Art. 89: both the closing business (c. 1) and the seasonal term (c. 2)."""
    ccnl = load_ccnl("pubblici-esercizi-fipe-angem")
    chosen = {"seasonal_business": options}
    assert seasonal_worker(ccnl, contract, chosen) is expected


@pytest.mark.parametrize(
    ("named", "subsector", "found"),
    [
        ((), None, True),
        ((), "hotels", True),
        (("bars",), "bars", True),
        (("bars",), "hotels", False),
        (("bars",), None, False),
    ],
)
def test_the_bands_of_a_sub_sector(
    named: tuple[str, ...],
    subsector: str | None,
    found: bool,
) -> None:
    """Industria turistica art. 254: the bands are of the pubblici esercizi alone."""
    rule = _RULE.model_copy(update={"band_subsectors": named})

    assert rule.bands_of(subsector) == (rule.bands if found else ())


def test_sub_sectors_need_the_bands_they_name() -> None:
    """A rule without bands cannot say whose they are."""
    with pytest.raises(ValidationError, match="band_subsectors name"):
        SeasonalSupplement(band_subsectors=("bars",), provenance=_SOURCE)
