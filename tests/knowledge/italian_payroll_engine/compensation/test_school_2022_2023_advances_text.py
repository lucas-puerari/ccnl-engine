"""The historical IVC and 2023 statutory supplement remain separate."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_2022_2023_school_advances() -> None:
    """Art. 12 c. 1 p. 24; RGS school table p. 1 and MEF 2023 table p. 2.

    Collaborator 0-8: 1,343.31 x .003 -> 4.03; x .005 -> 6.72;
    conglobated 1,368.98 x .005 -> 6.84. The 1.5% supplement is
    20.15 in January, 20.53 from February; 6.84 + 20.53 = 27.37.
    """
    ccnl = load_ccnl("istruzione-ricerca-aran")
    row = ccnl.level_by_code("COLLABORATORE_SCOLASTICO")
    grid = {a.code: a for a in row.fixed_allowances}
    ivc, supplement = grid["IVC_2022_2023_0"], grid["SUPPLEMENT_2023_0"]
    assert ivc.months_per_year == supplement.months_per_year == 13
    assert ivc.tfr_relevant
    assert not supplement.tfr_relevant
    dates = (
        (date(2022, 4, 1), "4.03"),
        (date(2022, 6, 30), "4.03"),
        (date(2022, 7, 1), "6.72"),
        (date(2023, 1, 31), "6.72"),
        (date(2023, 2, 1), "6.84"),
        (date(2023, 12, 31), "6.84"),
    )
    for day, expected in dates:
        assert ivc.monthly.value_at(day) == Decimal(expected)
    assert not ivc.monthly.applies_on(date(2022, 3, 31))
    assert not ivc.monthly.applies_on(date(2024, 1, 1))
    assert not supplement.monthly.applies_on(date(2022, 12, 31))
    assert supplement.monthly.value_at(date(2023, 1, 31)) == Decimal("20.15")
    assert supplement.monthly.value_at(date(2023, 2, 1)) == Decimal("20.53")
    assert not supplement.monthly.applies_on(date(2024, 1, 1))
