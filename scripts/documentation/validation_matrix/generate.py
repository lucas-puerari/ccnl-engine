"""Regenerate docs/trust/validation-matrix.md: what validates each CCNL.

The raw count of tests says little about how far a CCNL is validated.  This
page crosses, for each verified CCNL and each one that
any evidence runs, the evidence the repository holds:

- reference cases (``tests/knowledge/italian_payroll_engine/period/reference_case/``):
  the primary source they cite, or the independent output they were
  checked against, and the totals, components and rates they pin;
- observed payslips replayed through the engine
  (``tests/knowledge/italian_payroll_engine/period/observed_payslip/``, ``replay``),
  only those valid under :mod:`scripts.provenance.replay.check`;
- the hand oracles of a year and a termination per contribution sector
  (``tests/knowledge/italian_payroll_engine/period/sector/scenarios.json``);
- the outputs each valid validation packet matched or explained
  (:func:`scripts.provenance.validation_packet.check.coverage`);
- the divergences of the review log, by decision, and the review dates.

The online index shows external comparisons of totals, not components or
rates. The evidence model retains the independence of each output separately.
Readiness depends on it: a verified CCNL must cover every total of
the definition of done, or list what it misses in the shrink-only baseline
of :mod:`scripts.provenance.readiness.check`.

Run with::

    uv run python scripts/documentation/validation_matrix/generate.py

Check for drift without writing (for CI)::

    uv run python scripts/documentation/validation_matrix/generate.py --check
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from collections.abc import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.documentation.validation_matrix.demo import render
from scripts.documentation.validation_matrix.page import render_page
from scripts.documentation.workers.rules import by_workers
from scripts.provenance.reference_case.check import (
    AXES,
    AXIS_OF,
    COMPONENTS,
    RULES,
    index,
)
from scripts.provenance.replay.check import credited_records
from scripts.provenance.rules import KNOWLEDGE_DIR
from scripts.provenance.validation_packet.check import (
    INDEPENDENCE_OF,
    PACKETS_DIR,
    coverage,
    packet_errors,
)

ROOT = Path(__file__).resolve().parents[3]
PAGE = ROOT / "docs" / "trust" / "validation-matrix.md"
DEMO = ROOT / "demo" / "validation.json"
_PERIOD = ROOT / "tests" / "knowledge" / "italian_payroll_engine" / "period"
SCENARIOS = _PERIOD / "sector" / "scenarios.json"
#: Outcome each divergence decision stands for.
_OUTCOMES = {
    "engine_bug": "engine bug fixed",
    "source_context_missing": "blocker",
    "accepted_external_variance": "explained variance",
    "external_artifact_error": "artifact rejected",
}


#: The kinds of independence, weakest first.
INDEPENDENCE: Final = ("source-linked", "hand oracle", "provider output")


@dataclass
class Row:
    """The evidence of one CCNL.

    ``outputs``, ``components`` and ``rules`` map each label to the kinds
    of independence of the evidence that pins it.  ``explained`` holds the
    outputs whose only independent evidence is a difference a packet explains.
    """

    readiness: str
    last_review: str
    review_due: str
    sources: set[str] = field(default_factory=set)
    cycles: set[str] = field(default_factory=set)
    relationships: set[str] = field(default_factory=set)
    variables: set[str] = field(default_factory=set)
    thresholds: set[str] = field(default_factory=set)
    outputs: dict[str, set[str]] = field(default_factory=dict)
    explained: set[str] = field(default_factory=set)
    components: dict[str, set[str]] = field(default_factory=dict)
    rules: dict[str, set[str]] = field(default_factory=dict)
    outcomes: set[str] = field(default_factory=set)

    def pin(self, labels: Iterable[str], independence: str) -> None:
        """Add each label, with the independence of its evidence.

        Raises:
            ValueError: If a label is no total, component or rule, or the
                independence is unknown.
        """
        if independence not in INDEPENDENCE:
            msg = f"unknown independence {independence!r}"
            raise ValueError(msg)
        for label in labels:
            if label in AXES:
                target = self.outputs
            elif label in COMPONENTS:
                target = self.components
            elif label in RULES:
                target = self.rules
            else:
                msg = f"unknown output, component or rule {label!r}"
                raise ValueError(msg)
            target.setdefault(label, set()).add(independence)

    def covered(self, output: str, independence: str) -> bool:
        """Tell whether evidence of ``independence`` pins the total ``output``.

        Returns:
            True when such evidence pins it.
        """
        return independence in self.outputs.get(output, set())

    @property
    def independence(self) -> set[str]:
        """Every kind of independence the evidence of the row holds."""
        pinned = (self.outputs, self.components, self.rules)
        return set().union(*(kinds for labels in pinned for kinds in labels.values()))

    @property
    def has_evidence(self) -> bool:
        """Whether any evidence runs the CCNL."""
        return bool(self.sources)


def _packets() -> list[dict[str, Any]]:
    """Return the validation packets, those of the largest CCNL first.

    Returns:
        The packets; those of one CCNL in file order.
    """
    packets = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(PACKETS_DIR.glob("*.json"))
    ]
    return sorted(packets, key=lambda p: by_workers(p["inputs"]["ccnl_id"]))


def _agreements() -> dict[str, Row]:
    rows: dict[str, Row] = {}
    files = (KNOWLEDGE_DIR / "agreement").glob("*.json")
    for path in sorted(files, key=lambda p: by_workers(p.stem)):
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        verification = data.get("verification") or {}
        reviews = verification.get("reviews") or []
        row = Row(
            readiness=verification.get("readiness", "draft"),
            last_review=reviews[-1]["date"] if reviews else "non indicato",
            review_due=verification.get("review_due") or "non indicato",
        )
        for review in reviews:
            for divergence in review.get("divergences") or []:
                row.outcomes.add(_OUTCOMES[divergence["decision"]])
        rows[path.stem] = row
    return rows


def _add_reference_cases(rows: dict[str, Row]) -> None:
    for ccnl, cases in index().items():
        row = rows[ccnl]
        for case in cases:
            if case.generated:
                # The totals it proves are those its validation packet covers.
                row.sources.add("payslip generated on fictitious data")
                continue
            verified = case.verification == "verified"
            row.sources.add("payslip or official example" if verified else "primary")
            row.cycles.add("ordinary month")
            row.relationships.add("permanent, full time")
            independence = "provider output" if verified else "source-linked"
            row.pin(case.axes + case.elements, independence)
            row.outcomes.add("match")


def _add_payslips(rows: dict[str, Row]) -> None:
    today = datetime.now(tz=UTC).date()
    for replay in credited_records(today).values():
        row = rows[replay["inputs"]["ccnl_id"]]
        row.sources.add("real payslip")
        row.cycles.add("ordinary month")
        row.relationships.add(f"{replay['inputs']['contract_type']}, ore non indicate")
        row.thresholds.add(f"addetti {replay['inputs']['headcount']}")
        row.pin((AXIS_OF[key] for key in replay["expected"]), "provider output")
        known = replay.get("known_differences") or []
        row.outcomes.add("explained variance" if known else "match")


def _add_oracles(rows: dict[str, Row]) -> None:
    scenarios: dict[str, Any] = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    for scenario in scenarios.values():
        row = rows[scenario["ccnl"]]
        row.sources.add("primary")
        row.cycles.update(scenario["cycles"])
        row.relationships.add(scenario["relationship"])
        row.variables.update(scenario["variables"])
        row.thresholds.update(scenario["thresholds"])
        row.pin(scenario["outputs"], "hand oracle")
        row.outcomes.add("match")


def _add_packets(rows: dict[str, Row]) -> None:
    matched = coverage(matched_only=True)
    for triple in sorted(coverage()):
        ccnl, output, independence = triple
        row = rows[ccnl]
        row.sources.add("validation packet")
        if triple in matched or row.covered(output, independence):
            row.outcomes.add("match")
        else:
            row.explained.add(output)
            row.outcomes.add("explained variance")
        row.pin([output], independence)


def matrix() -> dict[str, Row]:
    """Return the rows of the page, by CCNL id.

    Returns:
        A row for each verified CCNL and each one that
        any evidence runs, most workers first.
    """
    rows = _agreements()
    _add_reference_cases(rows)
    _add_payslips(rows)
    _add_oracles(rows)
    _add_packets(rows)
    return {
        ccnl: row
        for ccnl, row in rows.items()
        if row.has_evidence or row.readiness != "draft"
    }


def build_page(rows: dict[str, Row]) -> str:
    """Prepare the public data, including contracts without evidence.

    Returns:
        The Markdown index of independent comparisons.
    """
    packets = (
        packet["inputs"]["ccnl_id"]
        for packet in _packets()
        if not packet_errors(packet)
        and INDEPENDENCE_OF[packet["artifact"]["kind"]] == "provider output"
    )
    return render_page(_agreements() | rows, packets)


def main(argv: list[str]) -> int:
    """Write the page and the demo view, or check them.

    Returns:
        The exit code.
    """
    rows = matrix()
    page, demo = build_page(rows), render(rows)
    if "--check" in argv:
        stale = [
            name
            for name, path, text in (
                ("docs/trust/validation-matrix.md", PAGE, page),
                ("demo/validation.json", DEMO, demo),
            )
            if not path.exists() or path.read_text(encoding="utf-8") != text
        ]
        for name in stale:
            print(f"{name} is out of date.", file=sys.stderr)
        if stale:
            return 1
        print("OK: the validation matrix and the demo are up to date.")
        return 0
    PAGE.write_text(page, encoding="utf-8")
    DEMO.write_text(demo, encoding="utf-8")
    print(f"Written {PAGE} and {DEMO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
