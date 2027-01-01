"""The rows of a census: which are open and what each must state."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.census.models import (
    Census,
    CensusOrigin,
    Requirement,
    RequirementLinks,
    RequirementSource,
    RuleState,
)

_SOURCE = RequirementSource(document_id="text", section="art. 1")


def _row(**changes: object) -> Requirement:
    fields: dict[str, object] = {
        "id": "a_row",
        "institute": "sickness",
        "variant": "base",
        "source": _SOURCE,
        "state": RuleState.IMPLEMENTED,
    }
    return Requirement.model_validate({**fields, **changes})


def _refusal(**changes: object) -> str:
    with pytest.raises(ValidationError) as caught:
        _row(**changes)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


def test_a_row_read_from_the_text_states_only_what_it_must() -> None:
    """The defaults: origin text, no scenarios, no links to follow."""
    row = _row()

    assert row.origin is CensusOrigin.TEXT
    assert (row.discriminant, row.rule, row.calculation, row.remediation) == (
        "",
        "",
        "",
        "",
    )
    assert row.scenarios == ()
    assert row.links == RequirementLinks(limitations=(), rules=())


@pytest.mark.parametrize(
    ("state", "open_"),
    [
        (RuleState.IMPLEMENTED, False),
        (RuleState.ZERO, False),
        (RuleState.NOT_APPLICABLE, False),
        (RuleState.ABSENT, True),
        (RuleState.UNVERIFIED, True),
    ],
)
def test_only_an_absent_or_unverified_rule_leaves_a_row_open(
    state: RuleState, open_: bool
) -> None:
    """A row read from the text is closed once its rule is confirmed."""
    assert _row(state=state, remediation="read art. 2").open is open_


def test_a_seeded_row_stays_open_whatever_its_state() -> None:
    """The text has not been read yet."""
    row = _row(origin=CensusOrigin.SEEDED, remediation="read the text")

    assert row.open is True


def test_an_open_row_states_its_remediation() -> None:
    """A blank remediation does not count."""
    assert "states its remediation" in _refusal(
        state=RuleState.ABSENT, remediation="  "
    )


def test_a_row_read_from_the_text_names_its_source() -> None:
    """Only a seeded row may have none."""
    assert "names its source" in _refusal(source=None)
    seeded = _row(source=None, origin=CensusOrigin.SEEDED, remediation="read")
    assert seeded.source is None


def test_non_applicability_needs_a_source_even_on_a_seeded_row() -> None:
    """Saying that a rule does not apply is a reading of the text."""
    changes: dict[str, object] = {
        "origin": CensusOrigin.SEEDED,
        "state": RuleState.NOT_APPLICABLE,
        "remediation": "read",
    }

    assert "non-applicability" in _refusal(source=None, **changes)
    assert _row(**changes).source == _SOURCE


@pytest.mark.parametrize("ids", [("b_row", "a_row"), ("a_row", "a_row")])
def test_a_census_lists_unique_rows_sorted_by_id(ids: tuple[str, str]) -> None:
    """Out of order or repeated ids are refused."""
    rows = tuple(_row(id=name) for name in ids)

    with pytest.raises(ValidationError, match="sorted and unique"):
        Census(schema_version=1, ccnl_id="x", requirements=rows)


def test_a_census_keeps_its_sorted_rows() -> None:
    """The order given is the order kept."""
    rows = (_row(id="a_row"), _row(id="b_row"))

    census = Census(schema_version=1, ccnl_id="x", requirements=rows)

    assert [row.id for row in census.requirements] == ["a_row", "b_row"]
