"""Labels that outrun their evidence fail the schema gate, without a baseline."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any, Final

import pytest

from italian_payroll_engine.bundle.validators import provenance_label_errors
from scripts.provenance.label.check import (
    file_label_errors,
    label_errors,
    local_reference_errors,
    local_references,
    readiness_errors,
    record_reasons,
    weak_counts,
)
from scripts.provenance.rules import PayableRule, inventory

if TYPE_CHECKING:
    from pathlib import Path

_CITED: dict[str, Any] = {
    "source_document": {"document_id": "d", "url": "https://example.org/d.pdf"},
    "section": "Art. 1",
}
_PAYLOADS: list[dict[str, Any]] = [
    {"block": {"provenance": {"status": "derived", "location": _CITED}}},
    {"ruleset": {"source_type": "estimated"}, "x_provenance": {"status": "derived"}},
    {"levels": [{"provenance": {"status": "verified", "location": _CITED}}]},
    {
        "b": {
            "provenance": {"status": "derived", "location": _CITED, "note": "estimate"}
        }
    },
    {"rinnovo": {"source_status": "derived", "source": {"section": "c. 7"}}},
    {"b": {"provenance": {"status": "assumed"}}, "c": "text"},
]


@pytest.mark.parametrize("payload", _PAYLOADS)
def test_gate_and_loader_apply_the_same_rule(payload: dict[str, Any]) -> None:
    """The stdlib gate and the engine loader reject the same records."""
    assert file_label_errors(payload) == provenance_label_errors(payload)


def test_weak_record_has_no_reason() -> None:
    """An assumed or missing record claims no source."""
    assert record_reasons({"status": "assumed"}, estimated=True) == []


def _tree(root: Path, ccnl: dict[str, Any], fiscal: dict[str, Any]) -> Path:
    for group in (
        "agreement",
        "sector",
        "contribution",
        "surtax/regional",
        "limitation",
    ):
        (root / group).mkdir(parents=True)
    (root / "agreement" / "x.json").write_text(json.dumps(ccnl), "utf-8")
    (root / "sector" / "2026").mkdir()
    (root / "sector" / "2026" / "x.json").write_text(json.dumps(fiscal), "utf-8")
    return root


def test_label_errors_name_the_file_of_each_record(tmp_path: Path) -> None:
    """Every data file is scanned, payable rule or not."""
    derived = {"provenance": {"status": "derived", "location": _CITED}}
    root = _tree(
        tmp_path,
        {"apprenticeship": derived},
        {"ruleset": {"source_type": "estimated"}, "tfr": derived},
    )
    estimated = "its ruleset declares source_type 'estimated'"
    assert label_errors(root) == [
        f"sector/2026/x.json: tfr.provenance: derived: {estimated}"
    ]


def _ccnl(verification: dict[str, Any]) -> dict[str, Any]:
    return {"meta": {"ccnl_id": "x"}, "verification": verification}


def _weak(file: str = "agreement/x.json") -> PayableRule:
    return PayableRule(file, "accrual_rule", ("base_salary",), "missing")


_LOG: Final = {"reviews": [{"id": "r1", "date": "2026-10-10"}]}


@pytest.mark.parametrize(
    ("verification", "rules", "expected"),
    [
        ({}, (_weak(),), []),
        ({"readiness": "draft"}, (_weak(),), []),
        ({"readiness": "ai_verified", **_LOG}, (), []),
        (
            {"readiness": "human_verified", **_LOG},
            (_weak(), _weak(), _weak("sector/2026/x.json")),
            ["human_verified with 2 assumed or missing payable rule(s)"],
        ),
        (
            {"readiness": "ai_verified"},
            (),
            ["ai_verified without an entry in verification.reviews"],
        ),
    ],
)
def test_a_verified_ccnl_needs_a_review_and_no_weak_rule(
    tmp_path: Path,
    verification: dict[str, Any],
    rules: tuple[PayableRule, ...],
    expected: list[str],
) -> None:
    """A review log is required; only the payable rules of the CCNL file count."""
    root = _tree(tmp_path, _ccnl(verification), {})
    assert readiness_errors(rules, root) == [f"agreement/x.json: {e}" for e in expected]


def test_weak_counts_skip_sourced_rules() -> None:
    """Derived rules are not counted; files without a weak rule are left out."""
    rules = (
        _weak(),
        PayableRule("agreement/y.json", "r", ("tfr",), "derived"),
    )
    assert weak_counts(rules) == {"agreement/x.json": 1}


def test_bundle_has_no_label_beyond_its_evidence() -> None:
    """No record and no readiness of the bundle claims more than it records."""
    assert label_errors() == []
    assert readiness_errors(inventory()) == []


@pytest.mark.parametrize(
    "text",
    [
        "Local text: supplements/ccnl.txt.",
        "see .private/research/work/job",
        "file:ccnl-2021.txt",
        "survey/pages/18.txt, PDF p. 18",
        "missing clauses are in audit.md",
    ],
)
def test_a_local_file_is_no_source(text: str) -> None:
    """A text that names a file on the author's machine is found with its path."""
    found = local_references({"a": [{"note": text}]})
    assert [entry.split(":")[0] for entry in found] == ["a[0].note"]


@pytest.mark.parametrize(
    "node",
    [
        {"url": "https://example.org/files/ccnl.txt"},
        {"document_id": "ccnl-2017.txt"},
        {"fact": "employment.private_nurse_overtime"},
        {"note": "Art. 20, PDF p. 25"},
    ],
)
def test_public_citations_and_labels_pass(node: dict[str, str]) -> None:
    """A public URL, a label and a field name are not local files."""
    assert local_references(node) == []


def test_local_reference_names_its_file(tmp_path: Path) -> None:
    """The message names the data file, the field and the remedy."""
    (tmp_path / "x.json").write_text('{"note": "Local text: a/b.txt."}', "utf-8")
    assert local_reference_errors(tmp_path) == [
        "x.json: note: Local text:; cite the public URL"
    ]
