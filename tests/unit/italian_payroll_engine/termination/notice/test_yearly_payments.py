"""The monthly pay of the notice counts each element in the months that pay it.

Art. 2121 c. 1 c.c.: the year's pay over twelve.  An element of twelve months,
or an EDR paid in the 13th and not in the 14th, has no rateo of the months it
is left out of.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.element.indemnity.rules import (
    extra_months_unpaid,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance


def _allowance(months: int | None, **flags: object) -> Allowance:
    return Allowance.model_validate({
        "code": "A",
        "description": "a",
        "monthly": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "1.00"}
            ]
        },
        "months_per_year": months,
        **flags,
    })


def _chain(
    *allowances: tuple[Allowance, str], excluded: frozenset[int] = frozenset()
) -> MonthlyPayChain:
    return MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(30),
        allowances=tuple((a, Decimal(v)) for a, v in allowances),
        seniority_excluded_from=excluded,
    )


@pytest.mark.parametrize(
    ("months", "payments", "unpaid"),
    [
        (None, "14", "0"),
        (14, "14", "0"),
        (13, "14", "10"),
        (12, "14", "20"),
        (12, "13.5", "15"),
        # Never more than the payments of the CCNL.
        (14, "13", "0"),
    ],
)
def test_an_allowance_is_missing_from_the_months_that_do_not_pay_it(
    months: int | None, payments: str, unpaid: str
) -> None:
    """10 EUR a month, for each payment of the CCNL beyond its own."""
    chain = _chain((_allowance(months), "10"))

    assert extra_months_unpaid(chain, Decimal(payments)) == Decimal(unpaid)


def test_what_is_out_of_the_base_is_not_taken_off_it() -> None:
    """An element in kind or not indemnity-relevant is not in the monthly pay."""
    chain = _chain(
        (_allowance(12, in_kind=True), "10"),
        (_allowance(12, indemnity_relevant=False), "10"),
        (_allowance(12), "7"),
        (_allowance(13), "5"),
    )

    assert extra_months_unpaid(chain, Decimal(14)) == Decimal(2 * 7 + 5)


@pytest.mark.parametrize(
    ("excluded", "payments", "unpaid"),
    [
        ({14}, "14", "30"),
        ({14}, "13.5", "15"),
        ({14}, "13", "0"),
        ({14}, "12", "0"),
        ({13}, "14", "30"),
        ({13, 14}, "14", "60"),
    ],
)
def test_the_seniority_is_missing_from_the_months_it_does_not_enter(
    excluded: set[int], payments: str, unpaid: str
) -> None:
    """30 EUR of seniority for each extra month that leaves it out."""
    chain = _chain(excluded=frozenset(excluded))

    assert extra_months_unpaid(chain, Decimal(payments)) == Decimal(unpaid)
