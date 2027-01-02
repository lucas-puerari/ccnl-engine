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
from italian_payroll_engine.contribution.inail.types import (
    INAIL_IN_DOMESTIC_CONTRIBUTION,
    INAIL_NOT_APPLICABLE,
    InailCoverage,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.builders import run_context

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


def test_domestic_work_pays_inail_within_its_hourly_contribution() -> None:
    """No premium is accrued apart, whatever the employer states."""
    ctx = run_context(
        "lavoro-domestico-non-convivente",
        "B",
        weekly_hours=WeeklyHours(Decimal(20)),
        contributable_hours=ContributableHours(Decimal(86)),
    )

    premium = inail_premium(ctx, Decimal(1000))

    (decision,) = premium.decisions
    assert decision.reason_code == INAIL_IN_DOMESTIC_CONTRIBUTION
    assert decision.inputs["inail_position"] == "domestic"
    assert premium.entries == ()
    assert premium.issues == ()


def test_a_worker_stated_not_covered_owes_no_premium() -> None:
    """The decision records what rules the premium out."""
    employer = SimpleNamespace(inail_rate=InailCoverage.NOT_APPLICABLE)

    premium = inail_premium(_context(employer=employer), Decimal(1000))

    (decision,) = premium.decisions
    assert decision.reason_code == INAIL_NOT_APPLICABLE
    assert decision.inputs["inail_position"] == InailCoverage.NOT_APPLICABLE.value
    assert premium.issues == ()
