"""The evidence requirements and the shrink-only ratchet of the bundle."""

from __future__ import annotations

import json
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import CCNLVerification
from italian_payroll_engine.limitation.loaders import load_engine_limitations
from italian_payroll_engine.limitation.models import LimitationStatus
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from scripts.documentation.coverage.loaders import bundled_ccnls
from scripts.provenance.evidence.check import (
    ENGINE_LIMITATIONS,
    Snapshot,
    compare,
    deadline_errors,
    load_baseline,
    open_limitations,
    report_lines,
    schema_errors,
    snapshot,
    write_baseline,
)
from scripts.provenance.rules import KNOWLEDGE_DIR, PayableRule, inventory

if TYPE_CHECKING:
    from pathlib import Path

_DIGEST = "0" * 64
_VERIFIED: dict[str, object] = {
    "status": "verified",
    "location": {
        "source_document": {
            "document_id": "ccnl-x",
            "title": "CCNL X",
            "kind": "cnel",
            "sha256": _DIGEST,
        },
        "page": "12",
        "section": "Art. 7",
    },
    "extraction": {
        "method": "manual",
        "extraction_timestamp": "2026-09-01T00:00:00",
        "verified_by": "reviewer",
        "verified_at": "2026-09-02T00:00:00",
        "effective_from": "2026-01-01",
    },
}
_AI_VERIFIED: dict[str, object] = {
    "readiness": "ai_verified",
    "owner": "owner",
    "reviews": [
        {
            "id": "r1",
            "date": "2026-09-02",
            "reviewer": "claude-opus-5-5",
            "reviewer_kind": "ai",
            "scope": "Whole file",
            "outcome": "confirmed",
        }
    ],
    "review_due": "2027-03-02",
}


def _base_reviews() -> list[object]:
    """Return the seed review log with an iterable type.

    Returns:
        The seed entries.
    """
    reviews = _AI_VERIFIED["reviews"]
    assert isinstance(reviews, list)
    return reviews


def _note(variant: str, **extra: object) -> dict[str, object]:
    return {
        "kind": "simplification",
        "text": variant,
        "capability": "base_salary",
        "monetary_impact": "yes",
        "limitation": {"variant": variant, **extra},
    }


def _ccnl(**extra: object) -> dict[str, object]:
    return {
        "meta": {"ccnl_id": "x"},
        "ruleset": {"id": "ccnl/x"},
        "levels": [
            {
                "code": "A",
                "provenance": {"status": "assumed"},
                "base_salary": {"periods": [{"valid_from": "2026-01-01", "value": 1}]},
            }
        ],
        "parameters": {},
        **extra,
    }


def _knowledge(root: Path, ccnl: dict[str, object]) -> Path:
    """Write a knowledge tree with one CCNL and two engine limitations.

    Returns:
        The knowledge directory.
    """
    for group in (
        "agreement",
        "sector",
        "contribution",
        "surtax/regional",
        "limitation",
    ):
        (root / group).mkdir(parents=True)
    (root / "agreement" / "x.json").write_text(json.dumps(ccnl), "utf-8")
    engine = {
        "limitations": [
            {"id": "engine_open"},
            {"id": "engine_resolved", "status": "resolved"},
        ]
    }
    (root / ENGINE_LIMITATIONS).write_text(json.dumps(engine), "utf-8")
    return root


def test_snapshot_lists_weak_rules_and_limitations(tmp_path: Path) -> None:
    """Weak rules and open limitations are recorded."""
    notes = [
        _note("open_one"),
        _note("closed", status="resolved"),
        {"kind": "info", "text": "no limitation"},
        {**_note("no_capability"), "capability": None},
    ]
    root = _knowledge(tmp_path, _ccnl(coverage={"notes": notes}))
    found = snapshot(root)
    assert found.weak_rules == {
        "agreement/x.json": {
            "levels[A].base_salary[2026-01-01]": "assumed",
            "accrual_rule": "missing",
        }
    }
    assert found.open_limitations == {
        ENGINE_LIMITATIONS: ("engine_open",),
        "agreement/x.json": ("x/open_one",),
    }


def test_tree_without_weak_evidence_has_an_empty_snapshot(tmp_path: Path) -> None:
    """No open limitation: nothing is listed."""
    root = _knowledge(tmp_path, _ccnl())
    (root / ENGINE_LIMITATIONS).write_text('{"limitations": null}', "utf-8")
    assert open_limitations(root) == {}


_BASE = Snapshot(
    weak_rules={"f.json": {"a": "assumed", "b": "missing", "c": "assumed"}},
    open_limitations={"f.json": ("f/one",)},
)


def test_matching_snapshot_passes() -> None:
    """The bundle equal to its baseline neither grows nor goes stale."""
    ratchet = compare(_BASE, _BASE)
    assert ratchet.ok
    assert (ratchet.grown, ratchet.stale) == ((), ())


def test_new_or_weaker_entries_are_growth() -> None:
    """A new weak rule, a weaker rule or a new limitation all grow."""
    current = Snapshot(
        weak_rules={
            "f.json": {"a": "missing", "b": "missing", "c": "assumed"},
            "g.json": {"z": "assumed"},
        },
        open_limitations={"f.json": ("f/one", "f/two")},
    )
    ratchet = compare(current, _BASE)
    assert ratchet.grown == (
        "f.json: a: assumed became missing",
        "g.json: z: new assumed rule",
        "f.json: new open limitation f/two",
    )
    assert ratchet.stale == ()
    assert not ratchet.ok


def test_improved_entries_are_stale() -> None:
    """A stronger, fixed or removed entry must leave the baseline."""
    current = Snapshot(
        weak_rules={"f.json": {"a": "assumed", "b": "assumed"}},
        open_limitations={},
    )
    ratchet = compare(current, _BASE)
    assert ratchet.grown == ()
    assert ratchet.stale == (
        "f.json: b: missing is now assumed",
        "f.json: c: no longer assumed",
        "f.json: open limitation f/one no longer open",
    )
    assert not ratchet.ok


def test_baseline_round_trips(tmp_path: Path) -> None:
    """A written baseline reads back to the same snapshot, keys sorted."""
    path = tmp_path / "baseline.json"
    write_baseline(_BASE, path)
    assert load_baseline(path) == _BASE
    assert list(json.loads(path.read_text("utf-8"))["weak_rules"]["f.json"]) == [
        "a",
        "b",
        "c",
    ]


@pytest.mark.parametrize(
    ("document", "error", "fragment"),
    [
        ([], TypeError, "baseline must be a JSON object"),
        ({"weak_rules": []}, TypeError, "weak_rules must be"),
        ({"weak_rules": {"f": []}}, TypeError, r"weak_rules\[f\] must be"),
        ({"weak_rules": {"f": {"a": "derived"}}}, ValueError, "status other"),
        (
            {"weak_rules": {}, "open_limitations": {"f": [1]}},
            TypeError,
            r"open_limitations\[f\] must be a list",
        ),
    ],
)
def test_malformed_baseline_is_rejected(
    document: object, error: type[Exception], fragment: str
) -> None:
    """Every part of the baseline is checked for its shape."""
    with pytest.raises(error, match=fragment):
        Snapshot.from_json(document)


def test_baseline_with_invalid_json_is_rejected(tmp_path: Path) -> None:
    """A baseline that is not JSON names the file."""
    path = tmp_path / "baseline.json"
    path.write_text("{", "utf-8")
    with pytest.raises(ValueError, match="invalid JSON"):
        load_baseline(path)


def _verified_rule(record: dict[str, object]) -> PayableRule:
    return PayableRule("f.json", "rule", ("base_salary",), "verified", record)


def test_verified_rule_with_full_evidence_passes(tmp_path: Path) -> None:
    """The gate accepts it and so does the engine model."""
    root = _knowledge(tmp_path, _ccnl())
    assert schema_errors((_verified_rule(_VERIFIED),), root) == []
    assert RuleProvenance.model_validate(_VERIFIED).location is not None


def test_verified_rule_without_evidence_lists_each_gap(tmp_path: Path) -> None:
    """Reviewer, review date, exact location and document hash are required."""
    root = _knowledge(tmp_path, _ccnl())
    rule = PayableRule("f.json", "rule", ("base_salary",), "verified")
    assert schema_errors((rule,), root) == [
        "f.json: rule: verified without extraction.verified_by",
        "f.json: rule: verified without extraction.verified_at",
        "f.json: rule: verified without an exact location (location.page or section)",
        "f.json: rule: verified without location.source_document.sha256",
    ]


def test_verified_ccnl_rule_names_an_entry_of_the_review_log(tmp_path: Path) -> None:
    """In a CCNL file a verified rule points to the review that checked it."""
    root = _knowledge(tmp_path, _ccnl(verification=_AI_VERIFIED))
    extraction = _VERIFIED["extraction"]
    assert isinstance(extraction, dict)
    linked = {**_VERIFIED, "extraction": {**extraction, "review_id": "r1"}}
    unknown = {**_VERIFIED, "extraction": {**extraction, "review_id": "r9"}}
    rules = [
        PayableRule("agreement/x.json", path, ("base_salary",), "verified", record)
        for path, record in (
            ("linked", linked),
            ("unknown", unknown),
            ("none", _VERIFIED),
        )
    ]
    reason = "verified without an extraction.review_id in verification.reviews"
    assert schema_errors(tuple(rules), root) == [
        f"agreement/x.json: unknown: {reason}",
        f"agreement/x.json: none: {reason}",
    ]
    assert RuleProvenance.model_validate(linked).location is not None


def test_verified_ccnl_with_full_evidence_passes(tmp_path: Path) -> None:
    """Owner, reviewer and review dates are present; the model accepts them."""
    root = _knowledge(tmp_path, _ccnl(verification=_AI_VERIFIED))
    assert schema_errors((), root) == []
    assert CCNLVerification.model_validate(_AI_VERIFIED).owner == "owner"


@pytest.mark.parametrize(
    ("verification", "expected"),
    [
        (
            {"readiness": "ai_verified"},
            [
                "ai_verified without verification.owner",
                "ai_verified without a valid verification.review_due",
                "ai_verified without verification.reviews",
            ],
        ),
        (
            {"readiness": "human_verified"},
            [
                "human_verified without verification.owner",
                "human_verified without a valid verification.review_due",
                "human_verified without verification.reviews",
                "human_verified without a review by a person",
            ],
        ),
        ({"readiness": "draft"}, []),
        (
            {**_AI_VERIFIED, "review_due": "2026-09-02"},
            ["verification.review_due is not after the last review"],
        ),
        (
            {**_AI_VERIFIED, "review_due": "soon"},
            ["ai_verified without a valid verification.review_due"],
        ),
        (
            {**_AI_VERIFIED, "reviews": [{"id": "r1", "date": 20260902}]},
            [],
        ),
    ],
)
def test_verified_ccnl_without_evidence_fails(
    tmp_path: Path, verification: dict[str, object], expected: list[str]
) -> None:
    """Each missing field of a verified CCNL is listed."""
    root = _knowledge(tmp_path, _ccnl(verification=verification))
    assert schema_errors((), root) == [f"agreement/x.json: {e}" for e in expected]


_RECORDED: dict[str, object] = {
    "id": "r2",
    "date": "2026-10-24",
    "reviewer": "claude-opus-5-5",
    "reviewer_kind": "ai",
    "scope": "Base salaries",
    "independence": "separate_session",
    "checked": ["levels[A].base_salary 2026-01-01"],
    "sources": [{"url": "https://example.org/a.pdf", "sha256": "a" * 64}],
    "outcome": "confirmed",
}


@pytest.mark.parametrize(
    ("tier", "review", "expected"),
    [
        ("ai_verified", _RECORDED, []),
        ("draft", _RECORDED | {"independence": "same_process"}, []),
        (
            "ai_verified",
            _RECORDED | {"independence": "same_process"},
            ["review r2: reviewed by the process that extracted the values"],
        ),
        (
            "ai_verified",
            {k: v for k, v in _RECORDED.items() if k not in {"checked", "sources"}},
            ["review r2 without sources", "review r2 without checked"],
        ),
        (
            "ai_verified",
            {k: v for k, v in _RECORDED.items() if k != "independence"},
            ["review r2 without independence"],
        ),
        (
            "ai_verified",
            {k: v for k, v in _RECORDED.items() if k != "checked"}
            | {"date": "2026-10-23"},
            [],
        ),
    ],
)
def test_a_new_review_records_what_it_checked_and_its_independence(
    tmp_path: Path, tier: str, review: dict[str, object], expected: list[str]
) -> None:
    """From 24 October 2026 a review states its sources, checks and distance.

    A verified CCNL cannot be cleared by the run that extracted it;
    entries written before the rule are read as they are.
    """
    reviews = [*_base_reviews(), review]
    verification = _AI_VERIFIED | {"readiness": tier, "reviews": reviews}
    verification["review_due"] = "2027-06-01"
    root = _knowledge(tmp_path, _ccnl(verification=verification))
    assert schema_errors((), root) == [f"agreement/x.json: {e}" for e in expected]


_SAME = _RECORDED | {"independence": "same_process"}
_RECHECK = _RECORDED | {
    "id": "r3",
    "date": "2026-12-13",
    "independence": "separate_model",
    "checked": ["levels[A].base_salary 2026-01-01", "levels[B].base_salary 2026-01-01"],
    "rechecks": ["r2"],
}
_SAME_FAILS = "review r2: reviewed by the process that extracted the values"


@pytest.mark.parametrize(
    ("recheck", "expected"),
    [
        (_RECHECK, []),
        (_RECHECK | {"independence": "human"}, []),
        (
            _RECHECK | {"independence": "separate_session"},
            ["review r3: rechecks need a separate_model or human review", _SAME_FAILS],
        ),
        (
            _RECHECK | {"checked": ["levels[B].base_salary 2026-01-01"]},
            ["review r3: rechecks r2 without all its checked", _SAME_FAILS],
        ),
        (
            _RECHECK | {"date": "2026-10-23"},
            ["review r3: rechecks r2, no earlier entry", _SAME_FAILS],
        ),
        (
            _RECHECK | {"rechecks": ["r9"]},
            ["review r3: rechecks r9, no earlier entry", _SAME_FAILS],
        ),
    ],
)
def test_an_independent_recheck_clears_a_same_process_review(
    tmp_path: Path, recheck: dict[str, object], expected: list[str]
) -> None:
    """A later separate_model or human entry covering its checks clears it.

    The log keeps the same_process entry; a verified CCNL holds it only
    when an independent review compared every value it checked again.
    """
    reviews = [*_base_reviews(), _SAME, recheck]
    verification = _AI_VERIFIED | {"reviews": reviews, "review_due": "2027-06-01"}
    root = _knowledge(tmp_path, _ccnl(verification=verification))
    assert schema_errors((), root) == [f"agreement/x.json: {e}" for e in expected]


@pytest.mark.parametrize(
    ("person", "expected"),
    [
        (None, ["human_verified without a review by a person"]),
        ({"rechecks": ["r2"]}, []),
        ({"rechecks": []}, ["review r2: values not checked by a person"]),
        (
            {"rechecks": ["r2"], "reviewer_kind": "ai"},
            ["human_verified without a review by a person"],
        ),
    ],
)
def test_human_verified_requires_a_person_to_recheck_new_entries(
    tmp_path: Path, person: dict[str, object] | None, expected: list[str]
) -> None:
    """Only a person's complete recheck clears the recent AI entry."""
    reviews = [*_base_reviews(), _RECORDED]
    if person is not None:
        reviews.append(
            _RECORDED
            | {
                "id": "r3",
                "date": "2026-11-01",
                "reviewer": "Alice",
                "reviewer_kind": "human",
                "independence": "human",
                **person,
            }
        )
    verification = _AI_VERIFIED | {
        "readiness": "human_verified",
        "reviews": reviews,
    }
    root = _knowledge(tmp_path, _ccnl(verification=verification))
    assert schema_errors((), root) == [f"agreement/x.json: {e}" for e in expected]


def test_human_verified_does_not_require_rechecking_old_entries(
    tmp_path: Path,
) -> None:
    """Entries before 24 October 2026 need not be rechecked by a person."""
    old = _RECORDED | {"date": "2026-10-23", "id": "old"}
    person = _RECORDED | {
        "date": "2026-11-01",
        "id": "person",
        "reviewer_kind": "human",
        "independence": "human",
    }
    verification = _AI_VERIFIED | {
        "readiness": "human_verified",
        "reviews": [old, person],
    }
    root = _knowledge(tmp_path, _ccnl(verification=verification))
    assert schema_errors((), root) == []


def test_ccnl_ruleset_id_carries_the_ccnl_prefix(tmp_path: Path) -> None:
    """A CCNL ruleset id is ``ccnl/<ccnl_id>``."""
    root = _knowledge(tmp_path, _ccnl(ruleset={"id": "x"}))
    assert schema_errors((), root) == [
        "agreement/x.json: ruleset.id 'x' is not 'ccnl/x'"
    ]


def test_report_ranks_ccnl_files_by_weak_rules() -> None:
    """Capabilities are listed by name, CCNL files weakest first."""
    rules = (
        PayableRule("agreement/a.json", "r1", ("seniority",), "assumed"),
        PayableRule("agreement/b.json", "r1", ("base_salary",), "missing"),
        PayableRule("agreement/b.json", "r2", ("base_salary",), "assumed"),
        PayableRule("agreement/c.json", "r1", ("base_salary",), "derived"),
        PayableRule("sector/2026/t.json", "r1", ("irpef",), "assumed"),
    )
    assert report_lines(rules, top=1) == [
        "Rules per capability (verified / derived / assumed / missing):",
        "  base_salary: 0 / 1 / 1 / 1",
        "  irpef: 0 / 0 / 1 / 0",
        "  seniority: 0 / 0 / 1 / 0",
        "CCNL files with weak rules: 2; top 1:",
        "  agreement/b.json: 0 / 0 / 1 / 1",
    ]


def test_bundle_matches_the_committed_baseline() -> None:
    """The committed baseline lists exactly the weak evidence of the bundle."""
    ratchet = compare(snapshot(), load_baseline())
    assert ratchet.grown == ()
    assert ratchet.stale == ()


def test_bundle_meets_the_evidence_its_records_claim() -> None:
    """No verified rule or verified CCNL lacks its evidence."""
    assert schema_errors(inventory()) == []


def test_stdlib_reading_matches_the_engine_models() -> None:
    """Open limitations agree with the loaded models."""
    ccnls = bundled_ccnls()
    engine_open = {
        lim.id
        for lim in (
            *load_engine_limitations(),
            *(item for c in ccnls for item in c.limitations),
        )
        if lim.status is LimitationStatus.OPEN
    }
    found = snapshot()
    assert {i for ids in found.open_limitations.values() for i in ids} == engine_open


def _verification_file(root: Path, verification: dict[str, object]) -> Path:
    folder = root / "agreement"
    folder.mkdir(parents=True)
    payload = {"verification": verification}
    (folder / "x.json").write_text(json.dumps(payload), encoding="utf-8")
    return root


def _variance(review_by: str) -> dict[str, object]:
    return {
        "reviews": [
            {
                "id": "r1",
                "divergences": [
                    {"decision": "accepted_external_variance", "review_by": review_by}
                ],
            }
        ]
    }


@pytest.mark.parametrize(
    ("verification", "expected"),
    [
        ({"owner": "maintainer", "review_due": "2026-10-15"}, []),
        (
            {"owner": "maintainer", "review_due": "2026-10-14"},
            ["agreement/x.json: review overdue since 2026-10-14"],
        ),
        ({"owner": "maintainer"} | _variance("2026-10-15"), []),
        (
            {"owner": "maintainer"} | _variance("2026-10-14"),
            ["agreement/x.json: accepted variance overdue since 2026-10-14"],
        ),
        (
            _variance("2026-12-31"),
            ["agreement/x.json: divergence without verification.owner"],
        ),
    ],
)
def test_a_release_waits_for_overdue_deadlines(
    tmp_path: Path, verification: dict[str, object], expected: list[str]
) -> None:
    """A passed review_due or review_by, or an unowned divergence, blocks."""
    root = _verification_file(tmp_path, verification)
    assert deadline_errors(root, date(2026, 10, 15)) == expected


@pytest.mark.parametrize(
    ("verification", "expected"),
    [
        ({"owner": "maintainer", "review_due": "2026-12-14"}, []),
        (
            {"owner": "maintainer", "review_due": "2026-12-13"},
            ["agreement/x.json: review due on 2026-12-13, in 59 days"],
        ),
        (
            {"owner": "maintainer"} | _variance("2026-10-16"),
            ["agreement/x.json: accepted variance due on 2026-10-16, in 1 days"],
        ),
        (
            {"owner": "maintainer", "review_due": "2026-10-14"},
            ["agreement/x.json: review overdue since 2026-10-14"],
        ),
    ],
)
def test_the_weekly_job_warns_ahead_of_each_deadline(
    tmp_path: Path, verification: dict[str, object], expected: list[str]
) -> None:
    """``within`` reports the deadlines of the next days, the overdue ones too."""
    root = _verification_file(tmp_path, verification)
    assert deadline_errors(root, date(2026, 10, 15), within=60) == expected


def test_the_bundle_has_no_overdue_deadline_today() -> None:
    """Every deadline of the bundle is still ahead on 15 October 2026."""
    assert deadline_errors(KNOWLEDGE_DIR, date(2026, 10, 15)) == []
