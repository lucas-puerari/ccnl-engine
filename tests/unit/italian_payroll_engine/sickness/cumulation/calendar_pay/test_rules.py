"""Direct checks for the calendar-year sickness pay guarantee."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.cumulation.calendar_pay.models import (
    CalendarFullPay,
)
from italian_payroll_engine.sickness.cumulation.calendar_pay.rules import (
    calendar_pay_rate,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_DAY = date(2026, 3, 5)
_SOURCE = RuleProvenance(status=ProvenanceStatus.MISSING)
_ONE = Decimal(1)
_HALF = Decimal("0.50")


@pytest.mark.parametrize(
    ("enabled", "recognition", "days", "prior_recognised", "ordinary", "expected"),
    [
        (False, True, 2, False, _HALF, _HALF),
        (True, None, 2, False, _HALF, _HALF),
        (True, False, 2, False, _HALF, _HALF),
        (True, True, 2, False, _ONE, _ONE),
        (True, True, 2, False, _HALF, _ONE),
        (True, True, 3, False, _HALF, _HALF),
        # January 1 plus the two March days exceeds the two-day guarantee.
        (True, True, 2, True, _HALF, _HALF),
    ],
)
def test_annual_guarantee(
    enabled: bool,
    recognition: bool | None,
    days: int,
    prior_recognised: bool,
    ordinary: Decimal,
    expected: Decimal,
) -> None:
    """Count recognised days from January 1 before replacing the ordinary rate."""
    limit = CalendarFullPay(days=2, provenance=_SOURCE) if enabled else None
    outside = SicknessEpisode(
        "lastyear", date(2025, 1, 1), date(2025, 1, 2), inps_recognized=True
    )
    new_year = date(2026, 1, 1)
    prior = SicknessEpisode(
        "prior", new_year, new_year, inps_recognized=prior_recognised
    )
    episode = SicknessEpisode(
        "episode", _DAY - timedelta(days=days - 1), _DAY, inps_recognized=recognition
    )
    assert (
        calendar_pay_rate(limit, episode, (outside, prior), _DAY, ordinary) == expected
    )
