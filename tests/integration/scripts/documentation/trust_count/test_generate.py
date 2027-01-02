"""The counts quoted in docs/trust/ are generated from the bundle."""

from __future__ import annotations

import shutil
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.bundle.loaders import resources
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.limitation.models import ModelLimitation, MonetaryImpact
from italian_payroll_engine.limitation.scope.models import LimitationScope
from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness
from scripts.documentation.trust_count.generate import (
    TRUST_DIR,
    _bundled_ccnls,
    _limitation_counts,
    _limitation_effect,
    bundle_counts,
    main,
    render,
)
from scripts.provenance.rules import inventory

if TYPE_CHECKING:
    from pathlib import Path

_READINESS = "<!-- trust:readiness-ai -->{}<!-- /trust:readiness-ai -->"


@pytest.fixture
def trust_copy(tmp_path: Path) -> Path:
    """Return a writable copy of the committed trust pages.

    Returns:
        The directory holding the copy.
    """
    target = tmp_path / "trust"
    shutil.copytree(TRUST_DIR, target)
    return target


def _page_with(trust_dir: Path, marker: str) -> Path:
    return next(p for p in sorted(trust_dir.glob("*.md")) if marker in p.read_text())


def test_committed_trust_pages_match_bundle() -> None:
    """Every count quoted in docs/trust/ equals the one rendered from the data."""
    assert main(["--check"]) == 0


def test_render_fills_known_markers_and_keeps_unknown_ones() -> None:
    """A known marker gets its count; an unknown one is reported, not changed."""
    text = "a <!-- trust:x -->old<!-- /trust:x --> b <!-- trust:y -->?<!-- /trust:y -->"

    filled, names = render(text, {"x": "42"})

    assert filled == "a <!-- trust:x -->42<!-- /trust:x --> b " + text.split("b ")[1]
    assert names == {"x", "y"}


def test_stale_count_fails_check_and_is_rewritten(trust_copy: Path) -> None:
    """A drifted count fails the check untouched; write mode restores it."""
    page = _page_with(trust_copy, "trust:readiness-ai")
    original = page.read_text(encoding="utf-8")
    current = bundle_counts()["readiness-ai"]
    stale = original.replace(_READINESS.format(current), _READINESS.format(999))
    page.write_text(stale, encoding="utf-8")

    assert main(["--check"], trust_dir=trust_copy) == 1
    assert page.read_text(encoding="utf-8") == stale
    assert main([], trust_dir=trust_copy) == 0
    assert page.read_text(encoding="utf-8") == original


def test_unknown_marker_fails(trust_copy: Path) -> None:
    """A marker naming no count is an error, in both modes."""
    page = trust_copy / "extra.md"
    page.write_text("<!-- trust:nope -->1<!-- /trust:nope -->\n", encoding="utf-8")

    assert main(["--check"], trust_dir=trust_copy) == 1
    assert main([], trust_dir=trust_copy) == 1


def test_count_quoted_by_no_page_fails(trust_copy: Path) -> None:
    """Deleting the page that quotes a count cannot hide a stale number."""
    _page_with(trust_copy, "trust:readiness-draft").unlink()

    assert main(["--check"], trust_dir=trust_copy) == 1


def test_readiness_counts_follow_the_loader_default() -> None:
    """Files without a readiness key count as the model default."""
    counts = bundle_counts()
    readiness = [
        load_ccnl(path.name.removesuffix(".json")).verification.readiness
        for path in resources("agreement")
    ]

    assert len(readiness) == int(counts["ccnl-total"])
    for level, marker in (
        (RulesetReadiness.DRAFT, "readiness-draft"),
        (RulesetReadiness.AI_VERIFIED, "readiness-ai"),
        (RulesetReadiness.HUMAN_VERIFIED, "readiness-human"),
    ):
        assert readiness.count(level) == int(counts[marker])


def test_holding_limits_by_payroll_year() -> None:
    """The 2026 split excludes closed entries and counts the three live paths later."""
    ccnls = _bundled_ccnls()
    counts = _limitation_counts(ccnls, 2026)
    assert counts == {
        "limitations-closed": (
            "Limiti chiusi con una fonte: 125; limiti chiusi con una nostra scelta: 54."
        ),
        "limitations-year": "2026",
        "limitations-holding": "26",
        # Includes the declared AIOP-ARIS Table 2 residual at D4 and DS.
        "limitations-current": "7",
        # Includes the declared Distribuzione cooperativa vacancy allowance (Oct 2027).
        "limitations-later": "17",
        "limitations-none": "2",
        "limitations-past": "",
    }
    assert (
        _limitation_counts(ccnls, 2030)["limitations-current"]
        != counts["limitations-current"]
    )


def test_closure_counts_change_with_the_agreement_data() -> None:
    """Removing an agreement subtracts its closure, not any shared entry."""
    ccnls = _bundled_ccnls()
    without_bancari = [c for c in ccnls if c.meta.ccnl_id != "bancari-abi"]
    assert _limitation_counts(without_bancari, 2026)["limitations-closed"] == (
        "Limiti chiusi con una fonte: 125; limiti chiusi con una nostra scelta: 53."
    )


@pytest.mark.parametrize(
    ("scope", "impact", "path_years", "effect"),
    [
        (LimitationScope(), MonetaryImpact.NO, None, "none"),
        (
            LimitationScope(effective_until=date(2026, 1, 1)),
            MonetaryImpact.YES,
            None,
            "past",
        ),
        (LimitationScope(), MonetaryImpact.YES, {2026}, "past"),
        (LimitationScope(), MonetaryImpact.YES, set(), "none"),
        (
            LimitationScope(effective_from=date(2028, 1, 1)),
            MonetaryImpact.YES,
            {2027},
            "none",
        ),
        (
            LimitationScope(effective_until=date(2028, 1, 1)),
            MonetaryImpact.YES,
            {2028},
            "none",
        ),
    ],
)
def test_limitation_effect_respects_impact_dates_and_path(
    scope: LimitationScope,
    impact: MonetaryImpact,
    path_years: set[int] | None,
    effect: str,
) -> None:
    """Historical supported runs differ from limits that can never block."""
    lim = ModelLimitation(
        id="example",
        capability="irpef",
        variant="example",
        summary="Example limitation",
        monetary_impact=impact,
        rulesets=("example",),
        applies_when=scope,
        source="example",
        remediation="example",
    )
    assert _limitation_effect(lim, 2027, 2025, path_years) == effect


def test_provenance_table_splits_ccnl_rules_from_fiscal_blocks() -> None:
    """Every rule of a CCNL file counts under the CCNL column, none under fiscal."""
    rules = inventory()
    table = bundle_counts()["provenance-table"]
    assert "| Stato | Regole dei CCNL | Blocchi fiscali | Totale |" in table
    assert bundle_counts()["extra-months-assumed"] == "0 su 137"
    ccnl = sum(1 for r in rules if r.file.startswith("agreement/") and r.status)
    fiscal = sum(1 for r in rules if not r.file.startswith("agreement/") and r.status)
    lines = [line for line in table.splitlines() if line.startswith("| `")]
    rows = [line.split("|")[2:4] for line in lines]
    counts = [[int(cell.replace(" ", "")) for cell in row] for row in rows]
    assert sum(row[0] for row in counts) == ccnl > 0
    assert sum(row[1] for row in counts) == fiscal > 0
