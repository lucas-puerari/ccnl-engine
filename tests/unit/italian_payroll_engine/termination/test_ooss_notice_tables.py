"""The dated OOSS notice bands on both sides of the renewal and tenure limits."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause


@pytest.mark.parametrize(
    ("months", "part_month", "index"),
    [(60, False, 0), (60, True, 1), (120, False, 1), (120, True, 2)],
)
@pytest.mark.parametrize(
    ("level", "old", "new"),
    [
        ("1", (50, 55, 60), (50, 55, 60)),
        ("2", (45, 50, 55), (45, 50, 55)),
        ("3", (40, 45, 50), (40, 45, 50)),
        ("4", (30, 35, 40), (30, 35, 40)),
        ("5", (20, 25, 30), (30, 35, 40)),
        ("6", (20, 25, 30), (20, 25, 30)),
    ],
)
def test_notice_at_the_renewal(
    level: str,
    old: tuple[int, ...],
    new: tuple[int, ...],
    months: int,
    part_month: bool,
    index: int,
) -> None:
    """The last 2023-text day keeps dismissal; the first renewal day covers both."""
    rules = load_ccnl("ooss-unsic-confsal").work_rules
    assert rules is not None
    assert rules.notice is not None
    notice = rules.notice
    for day, cause, expected in (
        (date(2025, 12, 31), TerminationCause.DISMISSAL, old[index]),
        (date(2026, 1, 1), TerminationCause.DISMISSAL, new[index]),
        (date(2026, 1, 1), TerminationCause.RESIGNATION, new[index]),
    ):
        band = notice.band(level, cause, months, part_month=part_month, received_on=day)
        assert band is not None
        assert (band.months, band.days) == (0, expected)
    assert (
        notice.band(
            level,
            TerminationCause.RESIGNATION,
            months,
            part_month=part_month,
            received_on=date(2025, 12, 31),
        )
        is None
    )
