"""Verified calendar-day notice tables, including inclusive service ceilings."""

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.period.inputs import TerminationCause


@pytest.mark.parametrize(
    ("slug", "level", "service_months", "cause", "expected"),
    [
        ("fiori-recisi-ancef", "Q", 60, TerminationCause.DISMISSAL, (0, 90)),
        ("fiori-recisi-ancef", "Q", 61, TerminationCause.RESIGNATION, (0, 120)),
        ("fiori-recisi-ancef", "6", 121, TerminationCause.RESIGNATION, (0, 45)),
        ("uneba-uneba", "4S", 60, TerminationCause.RESIGNATION, (0, 25)),
        ("uneba-uneba", "4S", 61, TerminationCause.DISMISSAL, (0, 40)),
        ("uneba-uneba", "7", 121, TerminationCause.RESIGNATION, (0, 15)),
    ],
)
def test_notice_table(
    slug: str,
    level: str,
    service_months: int,
    cause: TerminationCause,
    expected: tuple[int, int],
) -> None:
    """Check both sides of a service ceiling and the UNEBA dismissal addition."""
    rules = load_ccnl(slug).work_rules
    assert rules is not None
    notice = rules.notice
    assert notice is not None
    band = notice.band(level, cause, service_months, None)
    assert band is not None
    assert (band.months, band.days) == expected
