"""The run that pays the permits of a year past their deadline."""

from __future__ import annotations

import pytest

from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.leave.deadline.models import PermitDeadline
from ccnl_engine.leave.deadline.rules import carries_permits, lapsing_year
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.run.types import PeriodId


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
