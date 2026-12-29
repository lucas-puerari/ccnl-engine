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
from scripts.documentation.workers.rules import by_workers
from scripts.provenance.reference_case.check import (
    AXES,
    AXIS_OF,
    COMPONENTS,
    RULES,
    index,
)
from scripts.provenance.replay.check import credited_records
from scripts.provenance.rules import CLEARED, KNOWLEDGE_DIR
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


def _cell(labels: set[str]) -> str:
    names = {
        "engine bug fixed": "errore del motore corretto",
        "blocker": "blocco",
        "explained variance": "differenza spiegata",
        "artifact rejected": "documento scartato",
        "payslip generated on fictitious data": "busta paga generata con dati fittizi",
        "payslip or official example": "busta paga o esempio ufficiale",
        "primary": "fonte primaria",
        "ordinary month": "mese ordinario",
        "permanent, full time": "tempo indeterminato, tempo pieno",
        "real payslip": "busta paga reale",
        "validation packet": "pacchetto di verifica",
        "match": "corrispondenza",
    }
    return ", ".join(sorted(names.get(label, label) for label in labels)) or "nessuno"


def _strongest(pinned: dict[str, set[str]]) -> str:
    """Render each label with the strongest independence that pins it.

    Returns:
        The labels of the cell, or a dash when none.
    """
    names = {
        "source-linked": "legato alla fonte",
        "hand oracle": "calcolo manuale",
        "provider output": "risultato esterno",
    }
    return (
        ", ".join(
            f"{label} ({names[max(kinds, key=INDEPENDENCE.index)]})"
            for label, kinds in sorted(pinned.items())
        )
        or "nessuno"
    )


def build_page(rows: dict[str, Row]) -> str:
    """Render the page.

    Returns:
        The Markdown of the page.
    """
    header = (
        "| CCNL | Stato della verifica | Fonte | Ciclo | Rapporto "
        "| Variabili | Soglie | Totali | Componenti | Aliquote e regole "
        "| Esito | Ultimo controllo | Prossimo controllo |"
    )
    lines = [
        "# Matrice di validazione { #validation-matrix }",
        "",
        (
            "<!-- Generated by scripts/documentation/validation_matrix/generate.py:"
            " do not edit. -->"
        ),
        "",
        (
            "La matrice mostra i controlli per ogni CCNL. I totali sono risultati "
            "completi della busta paga. Componenti e aliquote ne controllano solo "
            "una parte. Il confronto con la fonte controlla la trascrizione. Il "
            "calcolo manuale usa le stesse fonti. Il risultato di un altro programma "
            "è indipendente da quelle fonti. Una busta paga fittizia prodotta da un "
            "altro programma vale meno di una reale. Controllare il minimo non "
            "convalida il netto."
        ),
        "Lo stato della verifica dipende da questa pagina. Un CCNL verificato",
        "deve coprire ogni totale (minimo, lordo, contributi del dipendente e",
        "del datore, imposta, netto, TFR, costo del datore) sia con una prova",
        "qualsiasi sia con un risultato esterno. Altrimenti, i totali mancanti",
        "a ogni livello sono elencati in",
        "`scripts/provenance/readiness/baseline.json`. L'elenco può solo ridursi.",
        "",
        "## Confronti indipendenti { #independent-comparisons }",
        "",
        summary(rows),
        "",
        "## Prove per CCNL { #evidence-per-ccnl }",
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
        f"{len(rows)} CCNL elencati; {len(without)} senza prove"
        + (": " + ", ".join(f"`{c}`" for c in without) if without else "")
        + ".",
        "",
    ]
    return "\n".join(lines)


def _totals(labels: Iterable[str]) -> str:
    found = [a for a in AXES if a in set(labels)]
    return ", ".join(found) if found else "nessuno"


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
    verified CCNLs whose employer cost no independent output covers.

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
            "| CCNL | Livello | Scenario | Confrontato con | Totali corrispondenti "
            "| Differenza spiegata | Non confrontati |"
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
            f"{inputs['year']}-{inputs['month']:02d}, dati fittizi"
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
            "Totali corrispondenti a un risultato indipendente per CCNL "
            "(pacchetti di verifica, buste paga reali o generate, esempi ufficiali):"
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
        if row.readiness in CLEARED and "employer_cost" not in pinned[c]
    ]
    lines += [
        "",
        "Il costo del datore non ha un confronto indipendente per "
        + ", ".join(f"`{c}`" for c in uncovered)
        + " tra i CCNL verificati."
        if uncovered
        else (
            "Il costo del datore ha un confronto indipendente per ogni CCNL verificato."
        ),
        "",
        *verified_coverage(rows),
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
        "Cosa il risultato esterno non prova e quale testo lo prova:",
        "",
        "| CCNL | Non provato | Prova nel testo |",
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
        return "spiegato"
    if row.covered(output, "provider output"):
        return "indipendente"
    kinds = row.outputs.get(output, set())
    names = {"source-linked": "legato alla fonte", "hand oracle": "calcolo manuale"}
    strongest = max(kinds, key=INDEPENDENCE.index) if kinds else "nessuno"
    return names.get(strongest, strongest)


def verified_coverage(rows: dict[str, Row]) -> list[str]:
    """Render the proof of each total of the verified CCNLs.

    A pair of CCNL and total counts once, whatever the examples behind it;
    it says which outputs have an independent check, not the share of
    payslips that are right: a match on the base salary of an ordinary month
    proves no termination, leave, takeover or conguaglio.

    Returns:
        The lines of the table and of its counts.
    """
    verified = [c for c, row in rows.items() if row.readiness in CLEARED]
    lines = [
        (
            "Prova di ogni totale dei CCNL verificati: `indipendente` indica un "
            "risultato esterno corrispondente; `spiegato` indica una differenza "
            "spiegata dal pacchetto di verifica. Seguono calcolo manuale, "
            "legato alla fonte o nessuno se manca una prova."
        ),
        "",
        "| CCNL | " + " | ".join(AXES) + " |",
        "|---|" + "---|" * len(AXES),
    ]
    independent = dict.fromkeys(AXES, 0)
    for ccnl in verified:
        cells = [_evidence(rows[ccnl], a) for a in AXES]
        for axis, cell in zip(AXES, cells, strict=True):
            independent[axis] += cell == "indipendente"
        lines.append(f"| `{ccnl}` | " + " | ".join(cells) + " |")
    total = len(verified) * len(AXES)
    lines += [
        "",
        (
            f"Totali con un confronto indipendente: {sum(independent.values())} su "
            f"{total}; netto {independent['net']} su {len(verified)}; costo del "
            f"datore {independent['employer_cost']} su {len(verified)}."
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
