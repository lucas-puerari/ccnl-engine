"""SMI art. 31 B, signed 2022 PDF p. 46: professional apprentice levels.

The printed 2026 ERN table (renewal PDF p. 37) gives levels 1, 2, 3,
4 and 5 EUR 1,469.68, 1,760.02, 1,853.17, 1,938.95 and 2,037.96;
2S, 3S, 6, 7 and 8 pay EUR 1,799.17, 1,894.94, 2,175.37,
2,318.50 and 2,457.72.
The 2S and 3S economic differentiations do not add classification levels:
a level 4 apprentice starts at level 2, then reaches level 3 at month 15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    Apprentice,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("destination", "track", "months", "expected"),
    [
        ("4", "prof_L4", 14, "1760.02"),
        ("4", "prof_L4", 15, "1853.17"),
        ("4", "prof_L4", 30, "1938.95"),
        ("5", "prof_L5", 14, "1853.17"),
        ("5", "prof_L5", 15, "1938.95"),
        ("5", "prof_L5", 30, "2037.96"),
        ("3", "prof_L3", 11, "1469.68"),
        ("3", "prof_L3", 12, "1760.02"),
        ("2", "prof_L2", 12, "1760.02"),
        ("2S", "prof_L2S", 0, "1469.68"),
        ("2S", "prof_L2S", 12, "1799.17"),
        ("3S", "prof_L3S", 0, "1469.68"),
        ("3S", "prof_L3S", 12, "1760.02"),
        ("3S", "prof_L3S", 30, "1894.94"),
        ("6", "prof_L6_L8", 0, "1938.95"),
        ("6", "prof_L6_L8", 15, "2037.96"),
        ("7", "prof_L6_L8", 0, "2037.96"),
        ("7", "prof_L6_L8", 15, "2175.37"),
        ("8", "prof_L6_L8", 0, "2175.37"),
        ("8", "prof_L6_L8", 15, "2318.50"),
    ],
    ids=[
        "four-first",
        "four-second",
        "four-final",
        "five-first",
        "five-second",
        "five-final",
        "three-first",
        "three-second",
        "two-second",
        "two-super-first",
        "two-super-second",
        "three-super-first",
        "three-super-second",
        "three-super-final",
        "six-first",
        "six-second",
        "seven-first",
        "seven-second",
        "eight-first",
        "eight-second",
    ],
)
def test_professional_apprentice_reaches_the_printed_level(
    destination: str, track: str, months: int, expected: str
) -> None:
    """The signed schedule advances at months 12/15 and reaches the target at 30."""
    employment = Employment(
        ccnl_id="tessile-smi",
        level_code=destination,
        seniority=SeniorityFact(
            months=months,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Apprentice(months_elapsed=months, track=track),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=employment, year=2026, month=3)
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("base_salary")
        ),
        Decimal(0),
    ) == Decimal(expected)
