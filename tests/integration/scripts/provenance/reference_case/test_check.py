"""The reference cases of each CCNL and the evidence a verified CCNL needs."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from scripts.provenance.reference_case.check import (
    CaseEvidence,
    cleared_errors,
    generated_kind_errors,
    index,
    verified_count_errors,
)
from scripts.provenance.rules import KNOWLEDGE_DIR
from tests.integration.scripts.provenance.reference_case.payslip import generated_case

_SCRIPT = Path(__file__).parents[5] / "scripts" / "provenance" / "check.py"
_CASE: dict[str, object] = {
    "verification": "source_linked",
    "axes": ["base_salary"],
    "source": {"document": "CCNL", "section": "Art. 1"},
    "inputs": {"ccnl_id": "x"},
    "expected": {"base_salary": "1000.00"},
}


def _cases(root: Path, **cases: dict[str, object]) -> Path:
    """Write the reference cases ``cases`` under ``root``.

    Returns:
        The directory of the cases.
    """
    folder = root / "reference_case"
    folder.mkdir()
    for name, case in cases.items():
        (folder / f"{name}.json").write_text(json.dumps(case), encoding="utf-8")
    return folder


def _knowledge(root: Path, **tiers: str) -> Path:
    """Write one CCNL file per ``tiers`` entry, with that readiness.

    Returns:
        The knowledge directory.
    """
    folder = root / "agreement"
    folder.mkdir(parents=True)
    for ccnl_id, tier in tiers.items():
        payload = {"verification": {"readiness": tier}}
        (folder / f"{ccnl_id}.json").write_text(json.dumps(payload), encoding="utf-8")
    (folder / "untiered.json").write_text("{}", encoding="utf-8")
    return root


def test_the_index_maps_each_ccnl_to_its_valid_cases(tmp_path: Path) -> None:
    """An invalid case, or one with no CCNL, is no evidence."""
    folder = _cases(
        tmp_path,
        a=_CASE,
        b=_CASE | {"axes": []},
        c=_CASE | {"inputs": {}},
        d=_CASE | {"inputs": {"ccnl_id": "y"}},
        e=_CASE
        | {
            "inputs": {"ccnl_id": "y"},
            "axes": [],
            "elements": ["fixed_allowances"],
            "expected": {"fixed_allowances": "200.00"},
        },
    )

    assert index(folder) == {
        "x": (CaseEvidence("a.json", "source_linked", ("base_salary",)),),
        "y": (
            CaseEvidence("d.json", "source_linked", ("base_salary",)),
            CaseEvidence("e.json", "source_linked", (), ("fixed_allowances",)),
        ),
    }


_VERIFIED: dict[str, object] = _CASE | {
    "verification": "verified",
    "source": {
        "kind": "observed_payslip",
        "sha256": "a" * 64,
        "verified_by": "claude-opus-5-5",
        "verified_at": "2026-10-15",
        "independence": "issued by the payroll of the employer",
    },
    "tolerance": "0.00",
}


def test_a_verified_ccnl_needs_a_valid_and_a_verified_case(tmp_path: Path) -> None:
    """A source-linked case cannot clear a verified CCNL on its own."""
    knowledge = _knowledge(
        tmp_path / "k", x="ai_verified", y="human_verified", z="draft"
    )
    folder = _cases(tmp_path, a=_CASE, b=_VERIFIED | {"inputs": {"ccnl_id": "z"}})

    assert cleared_errors(knowledge, folder) == [
        "agreement/x.json: ai_verified without a verified reference case",
        "agreement/y.json: human_verified without a valid reference case",
        "agreement/y.json: human_verified without a verified reference case",
    ]


def test_a_verified_case_clears_an_ai_verified_ccnl(tmp_path: Path) -> None:
    """An AI-checked CCNL with an independent case has what it needs."""
    knowledge = _knowledge(tmp_path / "k", x="ai_verified")
    folder = _cases(tmp_path, a=_VERIFIED)

    assert cleared_errors(knowledge, folder) == []


def test_verified_cases_counts_the_verified_reference_cases(tmp_path: Path) -> None:
    """The field the engine reports as externally compared must hold."""
    knowledge = _knowledge(tmp_path / "k", x="draft", y="draft")
    folder = _cases(tmp_path, a=_VERIFIED, b=_CASE | {"inputs": {"ccnl_id": "y"}})
    for ccnl_id, count in (("x", 0), ("y", 1)):
        path = knowledge / "agreement" / f"{ccnl_id}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["verification"]["verified_cases"] = count
        path.write_text(json.dumps(data), encoding="utf-8")

    field = "verification.verified_cases is"
    assert verified_count_errors(knowledge, folder) == [
        f"agreement/x.json: {field} 0, the verified reference cases are 1",
        f"agreement/y.json: {field} 1, the verified reference cases are 0",
    ]


def test_a_generated_payslip_clears_a_verified_ccnl_and_is_counted_apart(
    tmp_path: Path,
) -> None:
    """It is evidence where there is no payslip, never counted as one."""
    knowledge = _knowledge(tmp_path / "k", x="ai_verified")
    folder = _cases(tmp_path, a=generated_case(tmp_path))

    assert cleared_errors(knowledge, folder) == []
    assert verified_count_errors(knowledge, folder) == [
        (
            "agreement/x.json: verification.generated_cases is 0, "
            "the generated reference cases are 1"
        )
    ]
    (evidence,) = index(folder)["x"]
    assert evidence.generated
    assert evidence.to_json()["kind"] == "provider_output"


def test_a_generated_payslip_does_not_stand_beside_a_real_one(tmp_path: Path) -> None:
    """A CCNL with a verified case or a replayed payslip refuses it."""
    alone = generated_case(tmp_path)
    folder = _cases(tmp_path, a=alone)
    message = (
        "reference_case/a.json: x has a payslip or an official example, "
        "which a generated payslip does not replace"
    )

    assert generated_kind_errors((), folder) == []
    assert generated_kind_errors({"y"}, folder) == []
    assert generated_kind_errors({"x"}, folder) == [message]
    (folder / "b.json").write_text(json.dumps(_VERIFIED), encoding="utf-8")
    assert generated_kind_errors((), folder) == [message]


def test_the_bundle_counts_its_verified_cases() -> None:
    """Every CCNL of the bundle records the verified cases it has."""
    assert verified_count_errors(KNOWLEDGE_DIR) == []


def test_the_bundle_binds_each_verified_ccnl_to_a_case() -> None:
    """Every verified CCNL of the bundle has a valid reference case."""
    assert cleared_errors(KNOWLEDGE_DIR) == []


def test_the_index_is_printed_from_the_command_line() -> None:
    """``--index`` prints each CCNL with its readiness and cases as JSON."""
    out = subprocess.run(
        [sys.executable, str(_SCRIPT), "--index"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    printed = json.loads(out)

    entry = printed["metalmeccanico-federmeccanica"]
    assert entry["readiness"] == "ai_verified"
    assert {
        "file": "metalmeccanico-federmeccanica_c3_2026_observed.json",
        "verification": "verified",
        "kind": "observed_payslip",
        "axes": ["base_salary"],
        "elements": [],
    } in entry["reference_cases"]
