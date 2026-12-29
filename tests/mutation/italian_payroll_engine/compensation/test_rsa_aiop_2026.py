"""RSA AIOP: the pay tables and the hourly divisor of the CCNL of 10 December 2026.

Art. 54 (pp. 36-37): the minimo totale of every level from 1 January 2027
and 1 January 2028, no table before; art. 56 (p. 37): the hourly pay is the
monthly pay over 165, from 11 December 2026 (art. 4: effects from the day
after the signature), 173 before.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("rsa-aiop")


_CCNL = load_ccnl("rsa-aiop")


def _minimum(level: str, day: date) -> Decimal:
    (found,) = (lv for lv in _CCNL.levels if lv.code == level)
    with rule_scope(ruleset="rsa-aiop", feature="base_salary"):
        return found.base_salary.value_at(day)


@pytest.mark.parametrize(
    ("level", "day", "expected"),
    [
        ("A", date(2026, 12, 31), "1223.57"),
        ("A", date(2027, 1, 1), "1321.46"),
        ("C", date(2027, 6, 1), "1533.38"),
        ("H", date(2027, 12, 31), "3558.25"),
        ("C", date(2028, 1, 1), "1561.78"),
        ("H", date(2028, 3, 1), "3624.15"),
    ],
)
def test_the_minimum_of_each_table(level: str, day: date, expected: str) -> None:
    """The 2023 table until the end of 2026, then those of 2027 and 2028."""
    assert _minimum(level, day) == Decimal(expected)


@pytest.mark.parametrize(
    ("day", "divisor"),
    [(date(2026, 12, 10), "173"), (date(2026, 12, 11), "165")],
)
def test_the_hourly_divisor_from_the_effect(day: date, divisor: str) -> None:
    """173 to the signature, 165 from the day after."""
    with rule_scope(ruleset="rsa-aiop", feature="hourly"):
        assert _CCNL.parameters.hourly_divisor.value_at(day) == Decimal(divisor)
