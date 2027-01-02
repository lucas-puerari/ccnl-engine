"""Verified readiness bound to explicit output and independence pairs."""

from __future__ import annotations

import subprocess
import sys
from typing import TYPE_CHECKING

from scripts.documentation.validation_matrix.generate import Row
from scripts.provenance.readiness.check import (
    load_baseline,
    main,
    missing_outputs,
    readiness_errors,
)
from scripts.provenance.reference_case.check import AXES

if TYPE_CHECKING:
    import pytest

_ALL = set(AXES)


def _row(readiness: str, outputs: set[str], independence: str = "hand oracle") -> Row:
    row = Row(readiness=readiness, last_review="—", review_due="—")
    row.pin(outputs, independence)
    return row


def _baseline(
    any_: dict[str, frozenset[str]] | None = None,
    provider: dict[str, frozenset[str]] | None = None,
) -> dict[str, dict[str, frozenset[str]]]:
    return {"any": any_ or {}, "provider output": provider or {}}


def test_only_verified_ccnls_must_cover_every_output() -> None:
    """A draft owes no output; both verified tiers must cover every output."""
    rows = {
        "full": _row("human_verified", _ALL),
        "half": _row("ai_verified", {"base_salary", "gross"}),
        "draft": _row("draft", set()),
    }

    assert missing_outputs(rows) == {"half": frozenset(_ALL - {"base_salary", "gross"})}


def test_components_and_rates_cover_no_output() -> None:
    """A row pinning every component and rate still misses every total."""
    row = _row("ai_verified", _ALL - {"gross", "employee_contributions"})
    labels = ["fixed_allowances", "employee_inps_rate", "contribution_base"]
    row.pin(labels, "provider output")

    assert missing_outputs({"x": row}) == {
        "x": frozenset({"gross", "employee_contributions"})
    }


def test_a_hand_oracle_never_covers_an_output_independently() -> None:
    """A provider output on the base salary, hand oracles on the rest.

    Every output has evidence, but only the base salary is independent:
    the union of the two sets would call the net independently covered.
    """
    row = _row("human_verified", _ALL)
    row.pin(["base_salary"], "provider output")

    assert missing_outputs({"x": row}) == {}
    assert missing_outputs({"x": row}, "provider output") == {
        "x": frozenset(_ALL - {"base_salary"})
    }


def test_a_rate_does_not_cover_the_contributions_independently() -> None:
    """An INPS rate from a payslip leaves the contribution totals uncovered."""
    row = _row("ai_verified", {"net"}, "provider output")
    row.pin(["employee_inps_rate"], "provider output")

    gaps = missing_outputs({"x": row}, "provider output")["x"]
    assert {"employee_contributions", "employer_contributions"} <= gaps
    assert "net" not in gaps


def test_a_gap_the_baseline_does_not_list_fails() -> None:
    """A new verified CCNL, or a lost output, fails at each level."""
    rows = {"x": _row("human_verified", _ALL - {"net", "tax"})}
    baseline = _baseline({"x": frozenset({"net"})}, {"x": frozenset(_ALL - {"gross"})})

    assert readiness_errors(rows, baseline) == [
        "agreement/x.json: verified without evidence for tax",
        "agreement/x.json: verified without provider output evidence for gross",
    ]


def test_the_baseline_only_shrinks() -> None:
    """An entry naming an output now covered, or a demoted CCNL, is stale."""
    rows = {
        "x": _row("ai_verified", _ALL - {"net"}),
        "y": _row("draft", set()),
        "z": _row("human_verified", _ALL, "provider output"),
    }
    baseline = _baseline(
        {"x": frozenset({"net", "tax"}), "y": frozenset({"net"})},
        {"x": frozenset(_ALL), "z": frozenset({"tfr"})},
    )

    stale = "now covered or the CCNL is a draft"
    entry = "entry of baseline.json"
    assert readiness_errors(rows, baseline) == [
        f"agreement/x.json: stale 'any' {entry}: tax {stale}",
        f"agreement/y.json: stale 'any' {entry}: net {stale}",
        f"agreement/z.json: stale 'provider output' {entry}: tfr {stale}",
    ]


def test_the_bundle_meets_its_baseline() -> None:
    """Every verified CCNL of the bundle covers its outputs or lists them.

    The only gap is a pay entered by us, for the CCNLs no independent source
    prices (decision of the maintainer of 27 December 2026).
    """
    typed = (
        "bancari-abi",
        "istituzioni-servizi-socio-assistenziali-anaste",
        "sanita-privata-aiop-aris",
    )
    pay = frozenset({"base_salary", "gross", "employer_cost"})
    assert readiness_errors() == []
    assert load_baseline() == {
        "any": {},
        "provider output": dict.fromkeys(typed, pay),
    }


def test_the_command_fails_on_a_verified_ccnl_that_falls_short(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The error goes to stderr, the count to stdout, the exit code is 1."""
    rows = {"x": _row("ai_verified", _ALL), "y": _row("draft", set())}
    monkeypatch.setattr("scripts.provenance.readiness.check.matrix", lambda: rows)
    monkeypatch.setattr("scripts.provenance.readiness.check.load_baseline", _baseline)

    assert main() == 1

    out, err = capsys.readouterr()
    assert out == "Verified CCNLs checked: 1; errors: 1\n"
    assert err.startswith("agreement/x.json: verified without provider output")


def test_the_command_checks_the_bundle_and_says_so() -> None:
    """Run as a module it prints what it checked: silence is not a pass."""
    done = subprocess.run(
        [sys.executable, "-m", "scripts.provenance.readiness.check"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert done.returncode == 0, done.stderr
    assert done.stdout.startswith("Verified CCNLs checked: ")
