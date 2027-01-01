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
from italian_payroll_engine.decision.models import CalculationStatus
from tests.unit.italian_payroll_engine.builders import run_context


@pytest.mark.parametrize(
    ("option", "recorded", "ytd", "cap", "status"),
    [
        (True, "true", 0, "true", CalculationStatus.FINAL),
        (False, "false", 0, "false", CalculationStatus.FINAL),
        (None, "none", 0, "false", CalculationStatus.FINAL),
        (None, "none", 121000, "undetermined", CalculationStatus.PROVISIONAL),
    ],
)
def test_the_option_and_the_cap_are_recorded_as_words(
    *, option: bool | None, recorded: str, ytd: int, cap: str, status: CalculationStatus
) -> None:
    """Enrolled in 1990: the option alone brings the worker under the cap.

    Without enrolment history, only the run crossing the cap is provisional
    (€121,000 + €2,158 > €122,295).
    """
    history = (
        None
        if option is None
        else ContributionHistory(date(1990, 1, 1), contributory_option=option)
    )
    ivs = IvsCeiling(Decimal(122295), Decimal(ytd), Decimal(2158), history, None)

    decision = ivs_ceiling_decision(run_context(), ivs)

    assert decision.inputs["contributory_option"] == recorded
    if history is None:
        assert decision.inputs["first_enrolled_on"] == "none"
        assert decision.inputs["ceiling_applies"] == cap
    else:
        assert decision.inputs["ceiling_applies"] == recorded
        assert decision.inputs["first_enrolled_on"] == "1990-01-01"
    assert decision.status is status
    assert decision.inputs["cohort_start"] == "1996-01-01"
    assert decision.inputs["legal_basis"] == "L. 335/1995 art. 2 c. 18; art. 1 c. 23"
    assert decision.inputs["ytd_base"] == Decimal(ytd)
