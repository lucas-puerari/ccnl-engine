"""The facts of the massimale as the decision records them."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.ceiling.inputs import ContributionHistory
from italian_payroll_engine.contribution.ceiling.services import (
    IvsCeiling,
    ivs_ceiling_decision,
)
from tests.unit.italian_payroll_engine.builders import run_context


@pytest.mark.parametrize(("option", "recorded"), [(True, "true"), (False, "false")])
def test_the_option_and_the_cap_are_recorded_as_words(
    *, option: bool, recorded: str
) -> None:
    """Enrolled in 1990: the option alone brings the worker under the cap."""
    history = ContributionHistory(date(1990, 1, 1), contributory_option=option)
    ivs = IvsCeiling(Decimal(122295), Decimal(0), Decimal(2158), history, None)

    decision = ivs_ceiling_decision(run_context(), ivs)

    assert decision.inputs["contributory_option"] == recorded
    assert decision.inputs["ceiling_applies"] == recorded
    assert decision.inputs["first_enrolled_on"] == "1990-01-01"
