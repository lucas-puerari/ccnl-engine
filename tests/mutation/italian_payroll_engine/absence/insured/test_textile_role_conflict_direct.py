"""Directly select or reject injury rules assigned by occupation."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.services import _injury_rules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_one_matching_role_is_selected_and_two_conflict() -> None:
    """One specialist inherits the injury clause; two matches are ambiguous."""
    work = load_ccnl("tessile-smi").work_rules
    assert work is not None
    clause = work.injury_rules_by_role["silk_finishing_superspecialist"]

    def context(roles: frozenset[str]) -> RunContext:
        return cast(
            "RunContext",
            SimpleNamespace(
                request=SimpleNamespace(
                    roles=roles,
                    employer=None,
                )
            ),
        )

    selected = _injury_rules(
        context(frozenset({"silk_finishing_superspecialist"})), work
    )
    assert selected is not None
    assert selected.injury == clause
    both = work.model_copy(
        update={
            "injury_rules_by_role": {
                **work.injury_rules_by_role,
                "second_specialist": clause,
            }
        }
    )
    with pytest.raises(
        InvalidInputError, match="more than one injury role applies"
    ) as raised:
        _injury_rules(
            context(frozenset({"silk_finishing_superspecialist", "second_specialist"})),
            both,
        )
    assert raised.value.field == "Employment.roles"
    assert raised.value.feature == "workplace_injury"
