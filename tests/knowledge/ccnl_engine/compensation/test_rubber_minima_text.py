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
    ("on", "minimum"),
    [(date(2026, 1, 1), "2021.12"), (date(2027, 4, 1), "2081.12")],
    ids=["2026", "2027"],
)
def test_signed_level_f_minimum(on: date, minimum: str) -> None:
    """The signed minimum table, PDF p. 1, fixes both F monthly amounts."""
    assert load_ccnl("gomma-plastica-federazione-gomma-plastica").level_by_code(
        "F"
    ).base_salary.value_at(on) == Decimal(minimum)
