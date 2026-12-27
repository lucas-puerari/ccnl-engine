"""Signed base Art. 18, PDF p. 45; signed minimum table, PDF p. 1.

Art. 18: "Per tutti i lavoratori la retribuzione oraria si ottiene dividendo
la retribuzione mensile per 173." At F, 2026 minimum 2021.12 / 173
is 11.6827745 EUR per hour before rounding. The signed table prints the
minima at F as 2021.12 and 2081.12 on the two effective dates.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_christmas_thirteenth_from_article_25() -> None:
    """Art. 25, signed base PDF pp. 57-58, adds one monthly pay at Christmas."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert ccnl.parameters.additional_months.value_at(date(2026, 12, 1)) == Decimal(13)


def test_hourly_divisor_from_article_18() -> None:
    """The signed base divides the monthly pay of every worker by 173."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(173)
    assert ccnl.level_by_code("F").base_salary.value_at(date(2026, 1, 1)) == Decimal(
        "2021.12"
    )
    assert Decimal("2021.12") / Decimal(173) > Decimal("11.68")
    assert Decimal("2021.12") / Decimal(173) < Decimal("11.69")


@pytest.mark.parametrize(
    ("on", "minima"),
    [
        (
            date(2026, 1, 1),
            (
                "1614.73 1796.11 1883.45 2021.12 2074.83 "
                "2162.08 2189.60 2218.74 2351.85 2497.83"
            ),
        ),
        (
            date(2027, 4, 1),
            (
                "1662.66 1849.43 1939.36 2081.12 2136.43 "
                "2226.26 2254.60 2284.61 2421.67 2571.98"
            ),
        ),
    ],
    ids=["2026", "2027"],
)
def test_signed_level_minima(on: date, minima: str) -> None:
    """All ten level amounts are transcribed from the signed table, PDF p. 1."""
    codes = ["I", "H", "G", "F", "E", "D", "C", "B", "A", "Q"]
    expected = dict(zip(codes, map(Decimal, minima.split()), strict=True))
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    actual = {code: ccnl.level_by_code(code).base_salary.value_at(on) for code in codes}
    assert actual == expected
