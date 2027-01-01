"""What the assurance of a year is combined from, and when it cannot be."""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.assurance.models import (
    BlockerCode,
    ResultAssurance,
    ResultBlocker,
)
from italian_payroll_engine.assurance.policies import EngineMode
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

_ASSURANCE = (
    PayrollEngine.bundled().calculate_period(period(commercio_l4(), 3)).assurance
)


def test_the_assurance_of_no_run_cannot_be_combined() -> None:
    """A year has at least one run."""
    with pytest.raises(ValueError, match="no run") as refused:
        ResultAssurance.combine(())

    assert str(refused.value) == "cannot combine the assurance of no run"


def test_runs_of_two_modes_cannot_be_combined() -> None:
    """The message names the modes."""
    operational = replace(_ASSURANCE, mode=EngineMode.OPERATIONAL)

    with pytest.raises(ValueError, match="different modes") as refused:
        ResultAssurance.combine((_ASSURANCE, operational))

    assert str(refused.value) == (
        "cannot combine runs of different modes: "
        f"{sorted((EngineMode.SIMULATION, EngineMode.OPERATIONAL))}"
    )


def test_one_ruleset_with_two_contents_blocks_the_year() -> None:
    """The blocker names the ruleset and the way out."""
    first = _ASSURANCE.rulesets[0]
    due = None if first.review_due else date(2027, 1, 1)
    other = replace(first, review_due=due)
    second = replace(_ASSURANCE, rulesets=(other,))
    name = str(first)

    combined = ResultAssurance.combine((_ASSURANCE, second))

    assert (
        ResultBlocker(
            BlockerCode.RULESET_CONFLICT,
            None,
            name,
            f"the knowledge repository returned different contents for {name}: "
            "give each content its own version, or read every run from one data set",
        )
        in combined.blockers
    )
