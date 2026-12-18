"""The band of an engagement and the order of the seasonal bands."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ccnl_engine.compensation.seasonal.models import SeasonalBand, SeasonalSupplement
from ccnl_engine.compensation.seasonal.rules import engagement_rate
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus, RuleProvenance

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
