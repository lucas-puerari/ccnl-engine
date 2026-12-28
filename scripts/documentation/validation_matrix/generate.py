"""Regenerate docs/trust/validation-matrix.md: what validates each CCNL.

The raw count of tests says little about how far a CCNL is validated.  This
page crosses, for each CCNL that is ``reviewed`` or ``production`` or that
any evidence runs, the evidence the repository holds:

- reference cases (``tests/knowledge/ccnl_engine/period/reference_case/``):
  the primary source they cite, or the independent output they were
  checked against, and the totals, components and rates they pin;
- observed payslips replayed through the engine
  (``tests/knowledge/ccnl_engine/period/observed_payslip/``, ``replay``),
  only those valid under :mod:`scripts.provenance.replay.check`;
- the hand oracles of a year and a termination per contribution sector
  (``tests/knowledge/ccnl_engine/period/sector/scenarios.json``);
- the outputs each valid validation packet matched or explained
  (:func:`scripts.provenance.validation_packet.check.coverage`);
- the divergences of the review log, by decision, and the review dates.

The columns follow the dimensions of the validation review: source,
cycle, relationship, variables, thresholds, outputs, outcome and freshness.
Outputs split in three columns: complete totals
(:data:`~scripts.provenance.reference_case.check.AXES`), components of a
total and rates or rules.  Only a total covers an output: fixed allowances
never stand for the gross, an INPS rate never for the contributions.

Each output keeps the independence of the evidence that pins it, as
``(ccnl, output, independence)`` triples: a provider output that pins the
base salary never lends its independence to the net a hand oracle pins.
A cell shows each output with the strongest independence that covers it.
Readiness depends on it: a ``production`` CCNL must cover every total of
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
    RESULTS,
    coverage,
    packet_errors,
)

ROOT = Path(__file__).resolve().parents[3]
PAGE = ROOT / "docs" / "trust" / "validation-matrix.md"
DEMO = ROOT / "demo" / "validation.json"
#: The markers around the summary of the independent comparisons.
_START = "<!-- validation-summary:start -->"
_END = "<!-- validation-summary:end -->"
_PERIOD = ROOT / "tests" / "knowledge" / "ccnl_engine" / "period"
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
            readiness=verification.get("readiness", "exploratory"),
            last_review=reviews[-1]["date"] if reviews else "—",
            review_due=verification.get("review_due") or "—",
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
        row.relationships.add(f"{replay['inputs']['contract_type']}, hours not stated")
        row.thresholds.add(f"headcount {replay['inputs']['headcount']}")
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
        A row for each CCNL that is ``reviewed`` or ``production`` or that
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
        if row.has_evidence or row.readiness != "exploratory"
    }


def _cell(labels: set[str]) -> str:
    return ", ".join(sorted(labels)) or "—"


def _strongest(pinned: dict[str, set[str]]) -> str:
    """Render each label with the strongest independence that pins it.

    Returns:
        The labels of the cell, or a dash when none.
    """
    return (
        ", ".join(
            f"{label} ({max(kinds, key=INDEPENDENCE.index)})"
            for label, kinds in sorted(pinned.items())
        )
        or "—"
    )


def build_page(rows: dict[str, Row]) -> str:
    """Render the page.

    Returns:
        The Markdown of the page.
    """
    header = (
        "| CCNL | Readiness | Source | Cycle | Relationship "
        "| Variables | Thresholds | Totals | Components | Rates and rules "
        "| Outcome | Last review | Review due |"
    )
    lines = [
        "# Validation matrix",
        "",
        (
            "<!-- Generated by scripts/documentation/validation_matrix/generate.py:"
            " do not edit. -->"
        ),
        "",
        "What validates each CCNL that is `reviewed` or `production` or that any",
        "evidence runs: reference cases, observed payslips replayed through the",
        "engine, the hand oracles of each contribution sector, and the",
        "divergences of the review log. `primary` evidence checks the",
        "transcription of a signed source; a `hand oracle` recomputes the",
        "pipeline from the same sources; only a `provider output` (a real",
        "payslip, an official worked example, the output of another payroll",
        "program) is independent of them. A `payslip generated on fictitious",
        "data` is weaker than a real one: nobody was paid with it.",
        "`Totals` lists the complete outputs compared; `Components` the parts",
        "of a total (fixed allowances, bases, tax components) and `Rates and",
        "rules` the rates compared: neither covers the total it belongs to.",
        "Each label shows the strongest independence of the evidence that",
        "pins it: a provider output on the base salary says nothing of the",
        "net a hand oracle pins on the same row.",
        "Readiness depends on the page: a `production` CCNL must cover every",
        "total (base salary, gross, employee and employer contributions, tax,",
        "net, TFR, employer cost), with any evidence and with a provider",
        "output, or list what it still misses at each level in",
        "`scripts/provenance/readiness/baseline.json`, a list that only shrinks.",
        "",
        "## Independent comparisons",
        "",
        summary(rows),
        "",
        "## Evidence per CCNL",
        "",
        header,
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    lines.extend(
        f"| `{ccnl}` | {row.readiness} | {_cell(row.sources)} "
        f"| {_cell(row.cycles)} "
        f"| {_cell(row.relationships)} | {_cell(row.variables)} "
        f"| {_cell(row.thresholds)} | {_strongest(row.outputs)} "
        f"| {_strongest(row.components)} | {_strongest(row.rules)} "
        f"| {_cell(row.outcomes)} | {row.last_review} | {row.review_due} |"
        for ccnl, row in rows.items()
    )
    without = [c for c, r in rows.items() if not r.has_evidence]
    lines += [
        "",
        f"{len(rows)} CCNLs listed; {len(without)} without any evidence"
        + (": " + ", ".join(f"`{c}`" for c in without) if without else "")
        + ".",
        "",
    ]
    return "\n".join(lines)


def _totals(labels: Iterable[str]) -> str:
    found = [a for a in AXES if a in set(labels)]
    return ", ".join(found) if found else "—"


def _group(output: dict[str, Any]) -> str:
    """Return the column of an output: matched, explained or not compared.

    Returns:
        ``"match"``, ``"explained"`` or ``"rest"``.
    """
    if output["result"] == "match":
        return "match"
    return "explained" if RESULTS[output["result"]] else "rest"


def summary(rows: dict[str, Row]) -> str:
    """Render the summary of the comparisons with independent outputs.

    One row per valid packet compared with a payroll provider or an official
    example (its scenario, the totals it matched, those whose difference it
    explained and those it left out), then
    the totals real payslips and official examples pin per CCNL, then the
    ``production`` CCNLs whose employer cost no independent output covers.

    Returns:
        The Markdown block, markers included.
    """
    lines = [
        _START,
        "",
        (
            "<!-- Generated by scripts/documentation/validation_matrix/generate.py:"
            " do not edit. -->"
        ),
        "",
        (
            "| CCNL | Level | Scenario | Compared with | Totals matched "
            "| Difference explained | Not compared |"
        ),
        "|---|---|---|---|---|---|---|",
    ]
    for packet in _packets():
        kind = packet["artifact"]["kind"]
        if packet_errors(packet) or INDEPENDENCE_OF[kind] != "provider output":
            continue
        inputs = packet["inputs"]
        scenario = (
            f"{inputs['scenario'].replace('_', ' ')}, "
            f"{inputs['year']}-{inputs['month']:02d}, synthetic inputs"
            + (f", `{inputs['subsector']}`" if "subsector" in inputs else "")
        )
        by_result = {
            group: [o["output"] for o in packet["outputs"] if _group(o) == group]
            for group in ("match", "explained", "rest")
        }
        lines.append(
            f"| `{inputs['ccnl_id']}` | {inputs['level_code']} | {scenario} "
            f"| {packet['versions']['provider']} | {_totals(by_result['match'])} "
            f"| {_totals(by_result['explained'])} | {_totals(by_result['rest'])} |"
        )
    pinned = {
        ccnl: [a for a in AXES if row.covered(a, "provider output")]
        for ccnl, row in rows.items()
    }
    lines += [
        "",
        (
            "Totals matched against any independent output (provider packets, "
            "real or generated payslips, official worked examples), per CCNL:"
        ),
        "",
    ]
    matched = {
        ccnl: [a for a in axes if a not in rows[ccnl].explained]
        for ccnl, axes in pinned.items()
    }
    lines += [
        f"- `{ccnl}`: {', '.join(axes)}" for ccnl, axes in matched.items() if axes
    ]
    uncovered = [
        c
        for c, row in rows.items()
        if row.readiness == "production" and "employer_cost" not in pinned[c]
    ]
    lines += [
        "",
        "Employer cost has no independent comparison for "
        + ", ".join(f"`{c}`" for c in uncovered)
        + " among the `production` CCNLs."
        if uncovered
        else "Employer cost has an independent comparison for every `production` CCNL.",
        "",
        *production_coverage(rows),
        *_limits(),
        "",
        _END,
    ]
    return "\n".join(lines)


def _limits() -> list[str]:
    """Render what the outputs of the providers do not prove.

    Returns:
        One row per limit a valid packet declares, with the text that stands
        for it; nothing when none does.
    """
    rows = [
        f"| `{packet['inputs']['ccnl_id']}` | {limit['limit']} "
        f"| {limit['text_evidence']} |"
        for packet in _packets()
        if not packet_errors(packet)
        for limit in packet.get("limits", [])
    ]
    head = [
        "",
        "What the output of the provider does not prove, and the text that does:",
        "",
        "| CCNL | Not proved | Text evidence |",
        "|---|---|---|",
    ]
    return [*head, *rows] if rows else []


def _evidence(row: Row, output: str) -> str:
    """Return the strongest kind of proof of a total of a CCNL.

    Returns:
        ``independent`` (a provider output matched it), ``explained`` (a
        provider packet explained its difference), ``hand oracle``,
        ``source-linked`` or a dash.
    """
    if output in row.explained:
        return "explained"
    if row.covered(output, "provider output"):
        return "independent"
    kinds = row.outputs.get(output, set())
    return max(kinds, key=INDEPENDENCE.index) if kinds else "—"


def production_coverage(rows: dict[str, Row]) -> list[str]:
    """Render the proof of each total of the ``production`` CCNLs.

    A pair of CCNL and total counts once, whatever the examples behind it;
    it says which outputs have an independent check, not the share of
    payslips that are right: a match on the base salary of an ordinary month
    proves no termination, leave, takeover or conguaglio.

    Returns:
        The lines of the table and of its counts.
    """
    production = [c for c, row in rows.items() if row.readiness == "production"]
    lines = [
        (
            "Proof of each total of the `production` CCNLs: `independent` (a "
            "provider output matched it), `explained` (a provider packet explained "
            "the difference), `hand oracle`, `source-linked`, or a dash for none."
        ),
        "",
        "| CCNL | " + " | ".join(AXES) + " |",
        "|---|" + "---|" * len(AXES),
    ]
    independent = dict.fromkeys(AXES, 0)
    for ccnl in production:
        cells = [_evidence(rows[ccnl], a) for a in AXES]
        for axis, cell in zip(AXES, cells, strict=True):
            independent[axis] += cell == "independent"
        lines.append(f"| `{ccnl}` | " + " | ".join(cells) + " |")
    total = len(production) * len(AXES)
    lines += [
        "",
        (
            f"Totals with an independent match: {sum(independent.values())} of "
            f"{total}; net {independent['net']} of {len(production)}; employer "
            f"cost {independent['employer_cost']} of {len(production)}."
        ),
    ]
    return lines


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
