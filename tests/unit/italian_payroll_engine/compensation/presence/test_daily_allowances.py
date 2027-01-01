"""Daily presence pay, checked against the source rates in G24-G26.

The 2025 Parte Specifica PDF pp. 41-42 (SHA256
 a9ea5e4a0d7c90bd3566c2858e2bdec2561f31824fa1710aadb996dd219465de)
states G24 2.73/3.97 + 3.00 from July 2025, G25 0.26 and G26 0.21/0.26.
"""

import pytest

from italian_payroll_engine import (
    PeriodFacts,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError


def test_g24_excludes_tfr_but_g25_g26_have_no_contractual_exclusion() -> None:
    """G24 20 x 5.73 = 114.60 excluded; G25/G26 5.20 each not excluded."""
    rules = {
        rule.code: rule
        for rule in load_ccnl(
            "trasporto-aereo-assaeroporti"
        ).parameters.daily_presence_allowances
    }
    assert not rules["G24_SHIFT_DAILY"].tfr_relevant
    assert not rules["G24_NONSHIFT_DAILY"].tfr_relevant
    assert rules["G25_SHIFT_DAILY"].tfr_relevant
    assert rules["G26_NEAR_DAILY"].tfr_relevant
    assert rules["G26_FAR_DAILY"].tfr_relevant


def test_site_days_cannot_exceed_work_days() -> None:
    """A site count of 21 cannot be paid as 21 x 0.21 for 20 workdays."""
    with pytest.raises(InvalidInputError) as caught:
        PeriodFacts(presence_days=20, site_presence_days=21)
    assert (caught.value.field, caught.value.feature) == (
        "PeriodFacts.site_presence_days",
        "period_facts",
    )


@pytest.mark.parametrize(
    ("field", "count"), [("presence_days", -1), ("site_presence_days", 32)]
)
def test_counts_outside_a_calendar_month_are_invalid(field: str, count: int) -> None:
    """Neither negative days nor more than 31 days can become earnings."""
    with pytest.raises(InvalidInputError) as caught:
        PeriodFacts(**{field: count})  # type: ignore[arg-type]
    assert (caught.value.field, caught.value.feature) == (
        f"PeriodFacts.{field}",
        "period_facts",
    )


@pytest.mark.parametrize("count", [0, 31])
def test_equal_site_and_work_counts_at_the_boundaries(count: int) -> None:
    """All site days may be work days even at the minimum and maximum."""
    facts = PeriodFacts(presence_days=count, site_presence_days=count)
    assert (facts.presence_days, facts.site_presence_days) == (count, count)
