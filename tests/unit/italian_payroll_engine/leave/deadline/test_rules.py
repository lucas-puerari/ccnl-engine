"""The run that pays the permits of a year past their deadline."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.deadline.rules import (
    carries_permits,
    deadline_of,
    lapsing_year,
)
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.types import PeriodId

_CLAUSE = RuleProvenance(status=ProvenanceStatus.ASSUMED)


def _deadline(**changes: object) -> PermitDeadline:
    return PermitDeadline.model_validate({
        "carry_until_month": 6,
        "buckets": (LeaveBucket.ROL,),
        **changes,
    })


@pytest.mark.parametrize(
    ("fixed", "choice", "carries"),
    [
        (False, None, None),
        (False, True, True),
        (False, False, False),
        (True, None, True),
        (True, False, True),
    ],
)
def test_the_ccnl_or_the_employer_carries(
    fixed: bool, choice: bool | None, carries: bool | None
) -> None:
    """A CCNL that carries them asks nothing."""
    employer = EmployerProfile(headcount=Headcount(20), permit_carryover=choice)

    assert carries_permits(_deadline(carry_fixed=fixed), employer) is carries


@pytest.mark.parametrize(
    ("choice", "carries"), [(None, False), (True, True), (False, False)]
)
def test_only_an_agreement_of_the_parties_carries(
    choice: bool | None, carries: bool
) -> None:
    """Portieri art. 84 c. 6: without one the year pays its permits."""
    employer = EmployerProfile(headcount=Headcount(20), permit_carryover=choice)

    assert carries_permits(_deadline(carry_by_agreement=True), employer) is carries


def test_a_fixed_deadline_leaves_nothing_to_the_parties() -> None:
    """The two flags exclude each other."""
    with pytest.raises(ValidationError, match=r"error, a deadline the CCNL fixes lea"):
        _deadline(carry_by_agreement=True, carry_fixed=True)


@pytest.mark.parametrize(
    ("carried", "month", "years", "year"),
    [
        (False, 12, 1, 2026),
        (False, 6, 1, None),
        (True, 6, 1, 2025),
        (True, 6, 2, 2024),
        (True, 12, 1, None),
        (None, 12, 1, None),
        (None, 6, 1, None),
    ],
)
def test_the_year_that_lapses(
    carried: bool | None, month: int, years: int, year: int | None
) -> None:
    """December for its own year, June for the year the CCNL carries."""
    employer = EmployerProfile(headcount=Headcount(20), permit_carryover=carried)

    assert (
        lapsing_year(_deadline(carry_years=years), PeriodId(2026, month), employer)
        == year
    )


def _apart(**changes: object) -> dict[str, object]:
    return {
        "carry_until_month": 12,
        "carry_years": 0,
        "carry_fixed": True,
        "buckets": (LeaveBucket.EX_FESTIVITA,),
        **changes,
    }


def test_the_deadline_of_other_buckets_falls_in_its_month() -> None:
    """June for the ROL, December for the ex festività of the same year."""
    deadline = _deadline(carry_fixed=True, apart=_apart())
    rules = LeaveRules(
        default_annual_days=Decimal(22),
        permits=tuple(
            PermitRules(bucket=bucket, annual_hours=(PermitHours(hours=Decimal(16)),))
            for bucket in (LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA)
        ),
        permit_deadline=deadline,
    )

    assert deadline.every_bucket == {LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA}
    assert deadline_of(rules, 12) == deadline.apart
    assert deadline_of(rules, 6) == deadline_of(rules, 11) == deadline


def test_a_deadline_alone_is_of_every_month() -> None:
    """No other one; without rules or without a deadline there is none."""
    deadline = _deadline()
    rules = LeaveRules(default_annual_days=Decimal(22), provenance=_CLAUSE)

    assert deadline.every_bucket == {LeaveBucket.ROL}
    assert deadline.of_month(12) == deadline.of_month(6) == deadline
    assert deadline_of(None, 12) is None
    assert deadline_of(rules, 12) is None


@pytest.mark.parametrize(
    ("fixed", "apart"),
    [
        (True, {"carry_until_month": 6}),
        (True, {"buckets": (LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA)}),
        (True, {"carry_fixed": False}),
        (False, {}),
    ],
    ids=["same-month", "same-bucket", "a-choice", "a-choice-of-the-first"],
)
def test_a_deadline_apart_is_of_another_month_and_buckets(
    fixed: bool, apart: dict[str, object]
) -> None:
    """The run of a month reads one deadline, which asks the employer nothing."""
    with pytest.raises(ValidationError, match="a deadline apart is fixed, of another"):
        _deadline(carry_fixed=fixed, apart=_apart(**apart))
