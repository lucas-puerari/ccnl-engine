"""The INAIL premium the employer accrues on the contribution base of the run.

Agenti immobiliari FIAIP IV, March 2026: the premium is the INPS base of the
run times the rate of the employer's position per mille (art. 29 DPR
1124/1965), an employer contribution that leaves the net pay unchanged.
"""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.contribution.inail.services import (
    INAIL_RATE_UNKNOWN,
    inail_premium,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_a_negative_rate_is_rejected() -> None:
    """The rate is a non-negative per mille."""
    with pytest.raises(InvalidInputError) as error:
        EmployerProfile(headcount=Headcount(1), inail_rate=Decimal(-1))
    assert error.value.field == "EmployerProfile.inail_rate"


def _context(
    *, insurer_bands: tuple[object, ...] = (), employer: object | None = None
) -> RunContext:
    """Build the facts of a run the premium reads.

    Returns:
        A stand-in for the run context, with no sector rate.
    """
    work = SimpleNamespace(
        insured_absence=SimpleNamespace(
            injury=SimpleNamespace(insurer_bands=insurer_bands)
        )
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(domestic_contributions=None, inail=None),
                ccnl=SimpleNamespace(work_rules=work),
            ),
            request=SimpleNamespace(employer=employer),
            worker_category=None,
            fiscal_year=2026,
        ),
    )


def test_an_agreement_with_its_own_insurer_owes_no_inail() -> None:
    """The decision records that another insurer covers the injuries."""
    (decision,) = inail_premium(_context(insurer_bands=(1,)), Decimal(1000)).decisions

    assert decision.reason_code == "inail_not_applicable"
    assert dict(decision.inputs) == {"inail_position": "other_insurer"}


def test_without_an_employer_profile_the_rate_is_unknown() -> None:
    """No profile and no sector rate: the missing-rate issue."""
    assert inail_premium(_context(), Decimal(1000)).issues == (INAIL_RATE_UNKNOWN,)
