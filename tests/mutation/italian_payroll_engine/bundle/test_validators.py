"""What a bundled data file is rejected with."""

from __future__ import annotations

import pytest

from italian_payroll_engine.bundle.validators import (
    has_citation,
    verify_provenance_labels,
    verify_ruleset_hash,
)
from italian_payroll_engine.errors import DataIntegrityError


def _payload(**rules: object) -> dict[str, object]:
    return {"ruleset": {"source_hash": "sha256:0"}, **rules}


def test_a_stale_hash_says_how_to_record_the_new_one() -> None:
    """The message names the file; the remediation names the commands."""
    with pytest.raises(DataIntegrityError) as refused:
        verify_ruleset_hash(_payload(), "tax.json")

    assert str(refused.value) == (
        "ruleset source_hash mismatch in tax.json; data file has been "
        "modified without updating its ruleset block."
    )
    assert refused.value.remediation == (
        "Regenerate the source_hash of the modified file: run "
        "make rehash (scripts/knowledge/update.py) for the CCNL files, "
        "or set it to "
        "italian_payroll_engine.provenance.ruleset.models.source_hash "
        "of the payload for the other files."
    )


def test_labels_without_a_source_are_all_listed_with_the_way_out() -> None:
    """Each record that claims more than it cites is named, in one error."""
    unsourced = {"provenance": {"status": "derived"}}

    with pytest.raises(DataIntegrityError) as refused:
        verify_provenance_labels({"a": unsourced, "b": unsourced}, "tax.json")

    reason = "derived: no citation (http(s) url and section or page)"
    assert str(refused.value) == (
        "provenance labels stronger than their evidence in tax.json: "
        f"a.provenance: {reason}; b.provenance: {reason}"
    )
    assert refused.value.remediation == (
        "Label the rule 'assumed' or cite the article and the URL of the "
        "source it is read from."
    )


@pytest.mark.parametrize("location", [None, "art. 3", []])
def test_a_location_that_is_not_a_record_cites_nothing(location: object) -> None:
    """A citation needs a document and a clause."""
    assert has_citation(location) is False
