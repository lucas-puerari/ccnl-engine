"""The sub-sectors of the employers a contractual fund covers."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.fund.health.subsector.models import EmployerSubsectors

_ARTISAN = frozenset({"artigianato"})


@pytest.mark.parametrize(
    ("fund", "artisan", "other", "unstated"),
    [
        (EmployerSubsectors(), True, True, True),
        (EmployerSubsectors(subsectors=_ARTISAN), True, False, False),
        (EmployerSubsectors(excluded_subsectors=_ARTISAN), False, True, True),
    ],
    ids=["every-employer", "one-subsector", "all-but-one"],
)
def test_a_fund_covers_its_subsectors(
    fund: EmployerSubsectors, *, artisan: bool, other: bool, unstated: bool
) -> None:
    """An employer without a sub-sector is one of the main sector."""
    assert fund.covers_subsector("artigianato") is artisan
    assert fund.covers_subsector("cooperazione") is other
    assert fund.covers_subsector(None) is unstated


def test_a_fund_states_one_of_the_two_lists() -> None:
    """The two lists together are refused."""
    with pytest.raises(
        ValidationError, match="states subsectors or excluded_subsectors, not both"
    ):
        EmployerSubsectors(subsectors=_ARTISAN, excluded_subsectors=_ARTISAN)
