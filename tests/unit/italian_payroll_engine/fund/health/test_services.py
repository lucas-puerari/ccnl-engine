"""Contractual funds of a run: the shares when paid, the element when not.

A synthetic fund is added to the bundled Turismo Federalberghi, level 4
(minimo 1,695.69 EUR from 1 May 2026): employer 10 EUR and worker 2 EUR a
month, a health fund (worker share out of the IRPEF base, 10% INPS
solidarity on the employer share), and an elemento distinto of 16 EUR for 14
months when the employer does not pay it.  A second fund, a bilateral body
on 0.10% of the minimo from the employer, covers the quadri only.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    InvalidInputError,
)
from italian_payroll_engine.fund.health.models import FundAmount


def test_the_funds_are_a_set_of_codes() -> None:
    """Anything but a set of codes is rejected."""
    with pytest.raises(InvalidInputError, match="contractual_funds"):
        EmployerProfile(headcount=Headcount(5), contractual_funds=["fondo"])  # type: ignore[arg-type]


def test_a_fund_amount_needs_a_value() -> None:
    """An amount with neither a monthly value nor a rate is rejected."""
    with pytest.raises(ValueError, match="monthly or annual amount or a rate"):
        FundAmount()
