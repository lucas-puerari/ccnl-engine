"""Mandatory job passages depend on role, cutoff, time in grade and facts."""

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


def test_missing_start_and_conflicting_jobs_cannot_be_priced() -> None:
    """No provisional minimum when the job or tenure cannot be selected."""
    worker = _worker(frozenset({"carrellista_logistica"}), None)
    with pytest.raises(InvalidInputError, match="date the level began"):
        with_role_transitions(_CCNL, worker, date(2027, 1, 1))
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
    with pytest.raises(InvalidInputError, match="multiple mandatory"):
        with_role_transitions(
            ccnl,
            _worker(
                frozenset({"carrellista_logistica", "other_forklift"}), date(2026, 1, 1)
            ),
            date(2027, 1, 1),
        )


def test_an_agreement_without_role_passages_is_unchanged() -> None:
    """The other agreements have no extra classification step."""
    plain = load_ccnl("uneba-uneba")
    assert (
        with_role_transitions(plain, _worker(frozenset(), None), date(2027, 1, 1))
        is plain
    )
