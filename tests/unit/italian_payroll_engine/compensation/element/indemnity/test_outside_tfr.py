"""The individual elements an indemnity holds and the TFR leaves out."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.element.indemnity.rules import (
    in_tfr,
    outside_tfr,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance


def _chain(months: int | None, **flags: object) -> MonthlyPayChain:
    allowance = Allowance.model_validate({
        "code": "ebna_element",
        "description": "a",
        "monthly": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "30.00"}
            ]
        },
        "months_per_year": months,
        "individual": True,
        "tfr_relevant": False,
        **flags,
    })
    return MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(0),
        allowances=((allowance, Decimal(30)),),
    )


@pytest.mark.parametrize(
    ("months", "payments", "outside"),
    [(None, 14, "35"), (13, 14, "32.5"), (13, 13, "32.5"), (14, 13, "32.5")],
)
def test_the_element_with_its_ratei(
    months: int | None, payments: int, outside: str
) -> None:
    """30.00 on the payments of the year that hold it, over twelve."""
    assert outside_tfr(_chain(months), Decimal(payments)) == Decimal(outside)


def test_the_month_alone() -> None:
    """The leave left is paid on the month, without the ratei."""
    assert outside_tfr(_chain(None)) == Decimal(30)
    assert outside_tfr(_chain(13)) == Decimal(30)


@pytest.mark.parametrize(
    "flags",
    [{"individual": False}, {"tfr_relevant": True}, {"indemnity_relevant": False}],
    ids=["of-the-level", "in-the-tfr", "not-in-the-indemnity"],
)
def test_the_elements_left_where_they_are(flags: dict[str, bool]) -> None:
    """An allowance of the level, one of the TFR, one out of the indemnities."""
    assert outside_tfr(_chain(None, **flags)) == 0


@pytest.mark.parametrize(
    ("outside", "expected"), [("0", "100.01"), ("30", "97.10"), ("1030", "0")]
)
def test_the_part_of_an_indemnity(outside: str, expected: str) -> None:
    """100.01 x 30 / 1,030 = 2.91 stays out."""
    part = in_tfr(Decimal("100.01"), Decimal(1030), Decimal(outside))

    assert part == Decimal(expected)
