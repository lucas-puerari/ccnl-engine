"""Mandatory job passages depend on role, cutoff, time in grade and facts."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import RoleTransition
from italian_payroll_engine.compensation.entry.role.rules import with_role_transitions
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import Permanent

_CCNL = load_ccnl("gomma-plastica-federazione-gomma-plastica")


def _worker(roles: frozenset[str], started: date | None) -> Employment:
    return Employment(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code="H",
        contract_type=Permanent(),
        roles=roles,
        level_started_on=started,
    )


def test_only_a_stated_eligible_role_after_the_cutoff_activates() -> None:
    """The transition never applies to another worker or a prior month."""
    worker = _worker(frozenset({"carrellista_logistica"}), date(2026, 1, 1))
    assert (
        with_role_transitions(_CCNL, worker, date(2026, 12, 1))
        .level_by_code("H")
        .transition_to
        is None
    )
    assert (
        with_role_transitions(
            _CCNL, _worker(frozenset(), date(2026, 1, 1)), date(2027, 1, 1)
        )
        .level_by_code("H")
        .transition_to
        is None
    )
    promoted = with_role_transitions(_CCNL, worker, date(2027, 1, 1)).level_by_code("H")
    assert (
        promoted.transition_to,
        promoted.transition_after_months,
        promoted.transition_by,
    ) == ("G", 12, None)


def test_immediate_i_passage_does_not_need_a_level_start() -> None:
    """The level-I closure applies on its day, not after a tenure period."""
    worker = Employment(
        ccnl_id=_CCNL.meta.ccnl_id,
        level_code="I",
        roles=frozenset({"produzione_aiuto_esecutivo"}),
        contract_type=Permanent(),
    )
    before = with_role_transitions(_CCNL, worker, date(2028, 11, 1))
    assert before.level_by_code("I").transition_to is None
    ready = with_role_transitions(_CCNL, worker, date(2028, 12, 1))
    level = ready.level_by_code("I")
    assert (
        level.transition_to,
        level.transition_by,
        level.transition_after_months,
    ) == (
        "H",
        date(2028, 12, 1),
        None,
    )


def test_a_role_for_another_stated_level_does_not_change_its_rule() -> None:
    """The selected H worker does not activate the I-to-H passage."""
    worker = _worker(frozenset({"produzione_aiuto_esecutivo"}), None)
    selected = with_role_transitions(_CCNL, worker, date(2028, 12, 1))
    assert selected.level_by_code("I").transition_to is None
    assert selected.level_by_code("H").transition_to is None


@pytest.mark.parametrize(
    ("roles", "started", "field", "message"),
    [
        (
            frozenset({"carrellista_logistica"}),
            None,
            "Employment.level_started_on",
            "the mandatory role passage needs the date the level began",
        ),
        (
            frozenset({"carrellista_logistica", "other_forklift"}),
            date(2026, 1, 1),
            "Employment.roles",
            "multiple mandatory role passages apply",
        ),
    ],
    ids=["missing-start", "conflicting-roles"],
)
def test_invalid_role_passages_identify_the_problem(
    roles: frozenset[str], started: date | None, field: str, message: str
) -> None:
    """No provisional minimum when the job or tenure cannot be selected."""
    h = _CCNL.level_by_code("H")
    extra = RoleTransition.model_validate({
        "role": "other_forklift",
        "to": "F",
        "from_day": "2027-01-01",
        "provenance": h.role_transitions[0].provenance,
    })
    ccnl = _CCNL.model_copy(
        update={
            "levels": tuple(
                level.model_copy(
                    update={"role_transitions": (*level.role_transitions, extra)}
                )
                if level.code == "H"
                else level
                for level in _CCNL.levels
            )
        }
    )
    with pytest.raises(InvalidInputError) as error:
        with_role_transitions(ccnl, _worker(roles, started), date(2027, 1, 1))
    assert (error.value.field, error.value.feature) == (field, "base_salary")
    assert str(error.value) == message


@pytest.mark.parametrize(
    ("check", "expected"), [(date(2027, 1, 31), "G"), (date(2027, 2, 1), None)]
)
def test_role_passage_includes_the_last_eligible_day(
    check: date, expected: str | None
) -> None:
    """The controlled H-to-G window ends January 31, not January 30."""
    end = date(2027, 1, 31)
    level = _CCNL.level_by_code("H")
    passage = level.role_transitions[0].model_copy(update={"until_day": end})
    configured = level.model_copy(update={"role_transitions": (passage,)})
    ccnl = _CCNL.model_copy(update={"levels": (configured,)})
    worker = _worker(frozenset({passage.role}), date(2026, 1, 1))
    assert (
        with_role_transitions(ccnl, worker, check).level_by_code("H").transition_to
        == expected
    )


def test_an_agreement_without_role_passages_is_unchanged() -> None:
    """The other agreements have no extra classification step."""
    plain = load_ccnl("uneba-uneba")
    assert (
        with_role_transitions(plain, _worker(frozenset(), None), date(2027, 1, 1))
        is plain
    )
