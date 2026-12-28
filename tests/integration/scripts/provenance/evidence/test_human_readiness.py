"""A person's review must cover every newly recorded AI review."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from scripts.provenance.evidence.check import schema_errors

if TYPE_CHECKING:
    from pathlib import Path


_AI = {
    "id": "ai",
    "date": "2026-10-24",
    "reviewer_kind": "ai",
    "independence": "separate_model",
    "checked": ["salary", "seniority"],
    "sources": ["signed contract"],
}
_PERSON = {
    "id": "person",
    "date": "2026-10-25",
    "reviewer_kind": "human",
    "independence": "human",
    "checked": ["salary", "seniority"],
    "sources": ["signed contract"],
    "rechecks": ["ai"],
}


@pytest.mark.parametrize(
    ("reviews", "expected"),
    [
        ([_AI], ["human_verified without a review by a person"]),
        ([_AI, _PERSON], []),
        (
            [_AI, _PERSON | {"checked": ["salary"]}],
            [
                "review person: rechecks ai without all its checked",
                "review ai: values not checked by a person",
            ],
        ),
        (
            [_AI, _PERSON | {"reviewer_kind": "ai"}],
            ["human_verified without a review by a person"],
        ),
        (
            [_AI | {"date": "2026-10-23"}, _PERSON | {"rechecks": []}],
            [],
        ),
    ],
)
def test_human_gate_requires_a_complete_person_recheck(
    tmp_path: Path, reviews: list[dict[str, object]], expected: list[str]
) -> None:
    """Only a real person who rechecked all recent values clears the gate."""
    folder = tmp_path / "agreement"
    folder.mkdir()
    (folder / "x.json").write_text(
        json.dumps({
            "meta": {"ccnl_id": "x"},
            "verification": {
                "readiness": "human_verified",
                "owner": "owner",
                "review_due": "2027-01-01",
                "reviews": reviews,
            },
        }),
        encoding="utf-8",
    )
    assert schema_errors((), tmp_path) == [
        f"agreement/x.json: {error}" for error in expected
    ]
