"""What a coverage note must declare, and the variants a file declares once."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.coverage.models import (
    CCNLCoverage,
    CoverageNote,
)
from italian_payroll_engine.agreement.types import NoteKind
from italian_payroll_engine.limitation.models import MonetaryImpact, NoteLimitation

_LIMIT = NoteLimitation(variant="a_variant", remediation="read the clause")


def _note(**fields: object) -> CoverageNote:
    return CoverageNote.model_validate({"text": "what differs", **fields})


def _refusal(**fields: object) -> str:
    with pytest.raises(ValidationError) as caught:
        _note(**fields)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


def _simplification(**changes: object) -> dict[str, object]:
    fields: dict[str, object] = {
        "kind": NoteKind.SIMPLIFICATION,
        "capability": "sickness",
        "monetary_impact": MonetaryImpact.YES,
        "limitation": _LIMIT,
    }
    return {**fields, **changes}


def test_a_missing_note_names_the_capability_it_limits() -> None:
    """Without it the gap lowers no coverage."""
    assert "name the capability" in _refusal(kind=NoteKind.MISSING)
    assert _note(kind=NoteKind.MISSING, capability="sickness").capability == "sickness"


@pytest.mark.parametrize(
    "fields",
    [
        {"kind": NoteKind.SIMPLIFICATION},
        {
            "kind": NoteKind.MISSING,
            "capability": "sickness",
            "monetary_impact": MonetaryImpact.NO,
        },
    ],
)
def test_only_a_simplification_states_a_monetary_impact(
    fields: dict[str, object],
) -> None:
    """A simplification without one, another kind with one."""
    assert "state a monetary_impact" in _refusal(**fields)


def test_only_a_simplification_declares_a_limitation() -> None:
    """A missing rule is not a simplification of one."""
    message = _refusal(kind=NoteKind.MISSING, capability="sickness", limitation=_LIMIT)

    assert "only a 'simplification' note" in message


@pytest.mark.parametrize("impact", [MonetaryImpact.YES, MonetaryImpact.UNKNOWN])
@pytest.mark.parametrize("left_out", ["capability", "limitation"])
def test_a_simplification_that_can_move_an_amount_is_typed(
    impact: MonetaryImpact, left_out: str
) -> None:
    """It names its capability and declares its limitation."""
    fields = _simplification(monetary_impact=impact)

    assert _note(**fields).monetary_impact is impact
    del fields[left_out]
    assert "monetary impact" in _refusal(**fields)


def test_a_simplification_without_impact_may_stay_free_text() -> None:
    """No amount moves, so nothing has to be declared."""
    note = _note(kind=NoteKind.SIMPLIFICATION, monetary_impact=MonetaryImpact.NO)

    assert (note.capability, note.limitation) == (None, None)


def test_a_declared_limitation_names_its_capability() -> None:
    """Even when it moves no amount."""
    fields = _simplification(monetary_impact=MonetaryImpact.NO, capability=None)

    assert "must name its capability" in _refusal(**fields)


def test_a_limitation_variant_is_declared_once_in_a_file() -> None:
    """Its id is the CCNL and the variant, so a second one would collide."""
    first = _note(**_simplification())
    other = _note(
        **_simplification(
            limitation=NoteLimitation(variant="another", remediation="read")
        )
    )

    assert len(CCNLCoverage(notes=(first, other)).notes) == 2
    with pytest.raises(ValidationError, match="declared twice: \\['a_variant'\\]"):
        CCNLCoverage(notes=(first, first))
