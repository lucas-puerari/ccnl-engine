"""Cemento art. 76: exact two-thirds terms by area and seniority."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause


@pytest.mark.parametrize(
    ("levels", "lengths"),
    [
        (("AE1", "AQ1", "AQ2"), ((0, 10), (0, 20), (0, 30))),
        (("AS1", "AS2", "AS3", "AC1", "AC2", "AC3"), ((0, 20), (1, 10), (2, 0))),
        (("AD1", "AD2", "AD3"), ((0, 40), (2, 0), (2, 20))),
    ],
)
@pytest.mark.parametrize(
    ("months", "part_month", "index"),
    [(60, False, 0), (60, True, 1), (120, False, 1), (120, True, 2)],
)
def test_resignation_bands_for_each_area(
    levels: tuple[str, ...],
    lengths: tuple[tuple[int, int], ...],
    months: int,
    part_month: bool,
    index: int,
) -> None:
    """Keep whole calendar months, using 30 days per residual month."""
    rules = load_ccnl("cemento-calce-gesso-industria").work_rules
    assert rules is not None
    assert rules.notice is not None
    notice = rules.notice
    for level in levels:
        band = notice.band(
            level, TerminationCause.RESIGNATION, months, part_month=part_month
        )
        assert band is not None
        assert (band.months, band.days) == lengths[index]
