"""CCNL coverage data for the contracts index and the capability matrix.

Every coverage cell comes from one derivation: the capability registry of
the fiscal year, lowered for a CCNL by the ``missing`` notes of its file
(``italian_payroll_engine.capability.support.services``).  The index and the
matrix render the same :func:`coverage_cells`, so they cannot disagree.

Functional coverage, source quality, completeness and readiness are separate
axes;
no percentage blends them.

Not part of the engine API -- documentation tooling only.
Regenerate output files with::

    uv run python scripts/documentation/coverage_matrix/generate.py
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.census.loaders import load_census
from italian_payroll_engine.agreement.facade import NoteKind
from italian_payroll_engine.bundle.loaders import resources
from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
)
from italian_payroll_engine.capability.registry.models import (
    CapabilityApplicability,
    CapabilityImplementation,
)
from italian_payroll_engine.capability.support.services import ccnl_capabilities
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.limitation.models import LimitationStatus
from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness
from scripts.completeness.survey import load_survey
from scripts.documentation.workers.rules import by_workers, workers_text
from scripts.provenance.rules import inventory

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.registry.models import (
        CapabilityCatalog,
        CapabilityEntry,
    )

#: Symbol of each implementation, shared by the index and the matrix.
IMPLEMENTATION_SYMBOL: dict[CapabilityImplementation, str] = {
    CapabilityImplementation.NATIVE: "✅",
    CapabilityImplementation.CALLER_SUPPLIED: "📝",
    CapabilityImplementation.PARTIAL: "⚠️",
    CapabilityImplementation.UNSUPPORTED: "🔲",
}

IMPLEMENTATION_LEGEND = """\
| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le \
parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |
"""

#: Symbol of a core path that is complete until a future publication.
_AWAITING = "⏳"

SOURCES_LEGEND = """\
| | Fonti: quante regole che muovono importi hanno questa prova |
|---|---|
| **v** | Verificate: valore ricontrollato sul documento citato |
| **d** | Derivate: valore letto o calcolato dal documento citato, senza un secondo \
controllo registrato |
| **p** | Presunte: stima o ricostruzione, la fonte non basta |
| **m** | Mancanti: nessuna fonte |

Per esempio `105 / 13 / 0 / 0`: 105 verificate, 13 derivate, nessuna presunta o \
mancante.
"""

#: Scope of a capability on the pages, in display order.
SCOPES = ("core", "scenario", "outside_input")

_SCOPE_TITLE = {
    "core": "Calcolo di base: a ogni calcolo, per ogni contratto",
    "scenario": (
        "Funzioni su richiesta: si calcolano se la richiesta dichiara l'evento,"
        " il fatto o la fine del rapporto"
    ),
    "outside_input": (
        "Fuori dai dati di ingresso: la richiesta non ha un campo per il fatto,"
        " quindi il motore non le calcola"
    ),
}

_STATUSES = ("verified", "derived", "assumed", "missing")

_READINESS_SYMBOL = {
    RulesetReadiness.DRAFT: "📝",
    RulesetReadiness.AI_VERIFIED: "🤖",
    RulesetReadiness.HUMAN_VERIFIED: "🧑",
}


@dataclass(frozen=True)
class CoverageCells:
    """Functional coverage of one CCNL as rendered on every page.

    Only what differs between contracts is a cell: the scenario features and
    the ones outside the input are the same for every contract and are shown
    once, by :func:`scope_summary`.

    Attributes:
        core: Symbol of the core payroll path for this contract.
        limits: Capabilities the contract's data leave partial (a
            ``missing`` note or a blocking limitation), comma separated, with
            the day from which an unpublished amount is needed; ``—`` when
            none.
    """

    core: str
    limits: str


def capability_scope(entry: CapabilityEntry) -> str:
    """Return the scope of a registry capability.

    A capability every run computes or decides, natively in the registry, is
    core. One the request has no field for is outside the input. The others
    apply in some scenarios: an event, a termination, or a decided capability
    the engine covers only in part (a foreign tax credit, a pension fund).

    Returns:
        One of :data:`SCOPES`.
    """
    if entry.applies_when is CapabilityApplicability.OUTSIDE_INPUT:
        return "outside_input"
    if entry.applies_when is CapabilityApplicability.ALWAYS or (
        entry.applies_when is CapabilityApplicability.DECIDED
        and entry.implementation is CapabilityImplementation.NATIVE
    ):
        return "core"
    return "scenario"


def _awaited_from(ccnl: CCNL, feature: str, year: int) -> date | None:
    """Return the day until which *feature* is complete, if it waits for data.

    Returns:
        The first day of *year* or later that needs an amount nobody published
        yet; ``None`` when the contract leaves the feature partial before it.
    """
    noted = any(
        note.kind is NoteKind.MISSING and note.capability == feature
        for note in ccnl.coverage.notes
    )
    holding = [x for x in ccnl.limitations if x.blocks and x.capability == feature]
    starts = [
        x.applies_when.effective_from
        for x in holding
        if x.status is LimitationStatus.AWAITING_PUBLICATION
        and x.applies_when.effective_from is not None
        and x.applies_when.effective_from.year >= year
    ]
    if noted or not starts or len(starts) < len(holding):
        return None
    return min(starts)


def coverage_cells(catalog: CapabilityCatalog, ccnl: CCNL) -> CoverageCells:
    """Return the functional coverage cells of *ccnl*.

    Returns:
        The symbol of the core path and the CCNL-specific limits.
    """
    capabilities = ccnl_capabilities(catalog, ccnl)
    scopes = {entry.feature: capability_scope(entry) for entry in catalog.capabilities}
    core = CapabilityImplementation.worst(
        c.implementation for c in capabilities if scopes[c.feature] == "core"
    )
    limited = sorted(c.feature for c in capabilities if c.limited_by_ccnl)
    awaited = {f: _awaited_from(ccnl, f, catalog.year) for f in limited}
    limits = [
        f"{feature} (dal {day:%d/%m/%Y})" if day else feature
        for feature, day in awaited.items()
    ]
    waiting = core is CapabilityImplementation.PARTIAL and all(
        awaited[f] for f in limited if scopes[f] == "core"
    )
    symbol = _AWAITING if waiting else IMPLEMENTATION_SYMBOL[core]
    return CoverageCells(symbol, ", ".join(limits) or "—")


def scope_summary(catalog: CapabilityCatalog) -> list[str]:
    """Return the registry capabilities by scope, the same for every contract.

    Returns:
        Markdown lines: one paragraph and capability list per scope.
    """
    lines: list[str] = []
    for scope in SCOPES:
        entries = [e for e in catalog.capabilities if capability_scope(e) == scope]
        lines.extend([f"**{_SCOPE_TITLE[scope]}** ({len(entries)}):", ""])
        lines.extend(
            f"- {IMPLEMENTATION_SYMBOL[e.implementation]} `{e.feature}`"
            f" ({e.implementation.value})"
            for e in entries
        )
        lines.append("")
    return lines


def registry_summary(catalog: CapabilityCatalog) -> list[str]:
    """Return the count of registry capabilities by scope and implementation.

    Returns:
        Markdown table lines, header included.
    """
    header = " | ".join(i.value for i in CapabilityImplementation)
    lines = [f"| Scope | {header} |", "|---|" + "---:|" * len(CapabilityImplementation)]
    for scope in SCOPES:
        counts = Counter(
            e.implementation
            for e in catalog.capabilities
            if capability_scope(e) == scope
        )
        cells = " | ".join(str(counts[i]) for i in CapabilityImplementation)
        lines.append(f"| {scope} | {cells} |")
    return lines


def latest_catalog_year() -> int:
    """Return the latest fiscal year with a bundled capability registry.

    Returns:
        The year of the newest ``capability/registry/<year>.json``.
    """
    return max(r.year for r in resources("capability/registry") if r.year is not None)


def bundled_ccnls() -> list[CCNL]:
    """Return every bundled CCNL, the one with most workers first.

    Returns:
        The CCNL models.
    """
    slugs = [r.name.removesuffix(".json") for r in resources("agreement")]
    return [load_ccnl(slug) for slug in sorted(slugs, key=by_workers)]


@dataclass(frozen=True)
class CCNLCoverageRow:
    """One row in the per-CCNL index table."""

    ccnl_id: str
    cnel_code: str
    name: str
    sector: str
    workers_estimate: str
    renewed: str | None
    """4-digit renewal year, e.g. '2024'. Empty string when not recorded."""
    cells: CoverageCells
    sources: str
    """Payable rules of the file by status: verified / derived / assumed / missing."""
    readiness: RulesetReadiness
    clauses: str


@dataclass(frozen=True)
class CoverageReport:
    """Aggregated coverage data for the full CCNL bundle."""

    ccnl_rows: list[CCNLCoverageRow]
    registry: list[str]
    """Markdown lines of :func:`scope_summary`."""
    generated_at: date


def clauses_modelled(ccnl_id: str) -> str:
    """Return how many clauses of the signed text the model holds.

    Returns:
        ``116 su 233``, the census rows closed and all of them; ``da
        leggere`` when the text was not read clause by clause yet.
    """
    census = load_census(ccnl_id)
    if census is None or load_survey(ccnl_id) is None:
        return "da leggere"
    rows = census.requirements
    return f"{sum(not row.open for row in rows)} su {len(rows)}"


def _sources_by_file() -> dict[str, str]:
    counts: dict[str, Counter[str]] = {}
    for rule in inventory():
        counts.setdefault(rule.file, Counter())[rule.status or "missing"] += 1
    return {
        file: " / ".join(str(bucket[s]) for s in _STATUSES)
        for file, bucket in counts.items()
    }


def build_coverage_report(year: int) -> CoverageReport:
    """Build the index data of every bundled CCNL for the registry of *year*.

    Returns:
        CoverageReport with per-CCNL rows, most workers first.
    """
    catalog = load_capability_catalog(year)
    sources = _sources_by_file()
    rows = [
        CCNLCoverageRow(
            ccnl_id=ccnl.meta.ccnl_id,
            cnel_code=ccnl.meta.cnel_code,
            name=ccnl.meta.name,
            sector=ccnl.meta.sector,
            workers_estimate=ccnl.meta.workers_estimate,
            renewed=ccnl.meta.agreement_date,
            cells=coverage_cells(catalog, ccnl),
            sources=sources.get(f"agreement/{ccnl.meta.ccnl_id}.json", "—"),
            readiness=ccnl.verification.readiness,
            clauses=clauses_modelled(ccnl.meta.ccnl_id),
        )
        for ccnl in bundled_ccnls()
    ]
    return CoverageReport(
        ccnl_rows=rows,
        registry=scope_summary(catalog),
        generated_at=datetime.now(tz=UTC).date(),
    )


#: Where the number of workers of each contract comes from, for both lists.
WORKERS_NOTE = """
[^1]: Dipendenti indicati dal CNEL per il codice del contratto nel 18° rapporto \
sui CCNL vigenti (31 dicembre 2023): media 2022 delle denunce INPS, Conto annuale \
2021 per il settore pubblico. Lavoro domestico: INPS, 2025. I contratti con lo \
stesso codice CNEL ripetono lo stesso totale. Igiene ambientale somma i due \
contratti del rapporto che ha sostituito. "Circa" indica una stima, dove il CNEL \
non pubblica un numero; un trattino indica che il numero manca.
"""

_REGISTER_PAGE = """\
# Registro tecnico

Per chi sviluppa o controlla i dati. Se cerchi il tuo contratto, parti da \
[Elenco dei contratti](../index.md).

**{count} file: {human} verificati da una persona, {ai} verificati da AI, \
{draft} in bozza.** Comprendono i contratti pubblici ARAN e un decreto del \
Presidente della Repubblica (DPR 53/2025[^2]). Una bozza serve solo per \
simulare: la modalità \
`operational` non la paga (vedi \
[le modalità](../../trust/reading-a-result.md#simulation-and-operational-modes)). \
Da Python li cerchi con `search_ccnls()`.

## Quattro aspetti separati

Nessuna percentuale li mescola: un contratto può essere coperto del tutto e \
restare una bozza che nessuno ha ricontrollato.

- **Copertura:** cosa calcola il motore, dal registro delle funzioni del {year}. \
**Base** vuol dire valutato o escluso a ogni calcolo; può anche decidere che non c'è \
niente da pagare. **Limiti** nomina le funzioni che i dati di questo contratto \
lasciano a metà (una nota `missing`, o un limite del modello con effetto sugli \
importi).
- **Fonti:** regole che muovono importi, per tipo di prova: la legenda è sopra la \
tabella.
- **Clausole:** clausole del testo firmato con una risposta, su quelle lette.
- **Verifica:** chi ha controllato gli importi: ancora nessuno (bozza), un modello di \
AI, o una persona (vedi \
[i livelli](../../trust/what-is-verified.md#the-three-levels)).

## Tabella

{legend}
{sources}
{table}

## Funzioni uguali per tutti i contratti

{scopes}
{notes}
[^2]: DPR 24 marzo 2025, n. 53 (GU n. 91 del 18 aprile 2025, SO): la paga delle \
Forze di polizia a ordinamento civile è fissata per decreto, non da un accordo \
depositato al CNEL.
"""


def auto_header(report: CoverageReport) -> str:
    """Return the comment that marks a generated list.

    Returns:
        The command that writes the page and the day it ran.
    """
    return (
        "<!-- auto-generated"
        " -- run: uv run python scripts/documentation/coverage_matrix/generate.py -->\n"
        f"<!-- generated: {report.generated_at} -->\n"
    )


def render_register_index(report: CoverageReport, year: int) -> str:
    """Return the technical list of every contract.

    Returns:
        Markdown of ``docs/contracts/register/index.md``.
    """
    tiers = Counter(row.readiness for row in report.ccnl_rows)
    table = [
        (
            "| # | CNEL | CCNL | Settore | Lavoratori[^1] | Rinnovo"
            " | Base | Limiti | Fonti (v / d / p / m) | Clausole | Verifica |"
        ),
        "|---|---|---|---|---:|:---:|:---:|---|---|---:|:---:|",
        *(
            f"| {i} | {row.cnel_code} | [{row.name}]({row.ccnl_id}.md) | {row.sector}"
            f" | {workers_text(row.workers_estimate)} | {(row.renewed or '-')[:4]}"
            f" | {row.cells.core} | {row.cells.limits} | {row.sources}"
            f" | {row.clauses} | {_READINESS_SYMBOL[row.readiness]} |"
            for i, row in enumerate(report.ccnl_rows, 1)
        ),
    ]
    page = _REGISTER_PAGE.format(
        count=len(report.ccnl_rows),
        human=tiers[RulesetReadiness.HUMAN_VERIFIED],
        ai=tiers[RulesetReadiness.AI_VERIFIED],
        draft=tiers[RulesetReadiness.DRAFT],
        year=year,
        legend=IMPLEMENTATION_LEGEND,
        sources=SOURCES_LEGEND,
        table="\n".join(table),
        scopes="\n".join(report.registry),
        notes=WORKERS_NOTE,
    )
    return f"{auto_header(report)}\n{page}"
