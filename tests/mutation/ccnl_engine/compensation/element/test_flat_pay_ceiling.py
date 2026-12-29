"""The reduced-hours domestic minimum cannot be extended above its ceiling."""

from decimal import Decimal

import pytest

from ccnl_engine import Employment, InvalidInputError
from ccnl_engine.inputs import NoPensionFund, Permanent, WeeklyHours
from tests.knowledge.ccnl_engine.seniority.builders import new_hire
from tests.knowledge.ccnl_engine.support import regular_period


def test_reduced_hours_domestic_job_rejects_thirty_one_hours() -> None:
    """Domestic CCNL art. 14(2): the flat monthly pay ends at 30 hours/week."""
    employment = Employment(
        ccnl_id="lavoro-domestico-convivente-orario-ridotto",
        level_code="B",
        contract_type=Permanent(),
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        weekly_hours=WeeklyHours(Decimal(31)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    with pytest.raises(InvalidInputError, match="up to 30") as error:
        regular_period(employment=employment)
    assert error.value.field == "Employment.weekly_hours"
    assert error.value.feature == "employment_facts"
