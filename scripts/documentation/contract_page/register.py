"""The technical register of a contract: how its data were read and checked.

It holds what serves who maintains or audits the data: coverage, sources,
review history, simplifications.  The card of the contract
(:mod:`scripts.documentation.contract_page.card`) is what a worker reads.
The notes written in the data are printed as they are, in English.
"""

from __future__ import annotations

import functools
from pathlib import Path
from typing import Any

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.capability.loaders import (
    load_capability_catalog,
)
from scripts.documentation.contract_page.italian import READINESS
from scripts.documentation.coverage.loaders import (
    IMPLEMENTATION_LEGEND,
    CoverageCells,
    clauses_modelled,
    coverage_cells,
    latest_catalog_year,
)
from scripts.documentation.limitation.generate import limitation_lines
from scripts.documentation.workers.rules import workers_text
from scripts.provenance.rules import STATUSES, count_by_file, inventory

ROOT = Path(__file__).resolve().parents[3]
#: Where a page links the contract file it is generated from.
REPOSITORY_FILE_URL = (
    "https://github.com/lucas-puerari/italian-payroll-engine/blob/main/"
    "src/italian_payroll_engine/knowledge/agreement/{ccnl_id}.json"
)

EXTRACTION_BADGE: dict[str, str] = {
    "manual": "🧑 A mano",
    "ai": "🤖 Con l'aiuto dell'AI",
    "back_calculation": "🔢 Calcolo a ritroso",
    "import": "📥 Importazione",
}


def _latest_value(periods: list[dict[str, Any]]) -> str | None:
    """Return the amount from the most recent period in a time-series.

    Returns:
        The ``amount`` or ``value`` from the last period, or ``None`` when
        the periods list is empty.
    """
    if not periods:
        return None
    sorted_periods = sorted(periods, key=lambda p: p.get("valid_from", ""))
    last = sorted_periods[-1]
    return last.get("amount") or last.get("value")


def _latest_date(periods: list[dict[str, Any]]) -> str | None:
    """Return the start date of the most recent period.

    Returns:
        ISO-8601 string from the most recent ``valid_from`` key, or ``None``.
    """
    if not periods:
        return None
    sorted_periods = sorted(periods, key=lambda p: p.get("valid_from", ""))
    return sorted_periods[-1].get("valid_from")


def _fmt_eur(amount: str | None) -> str:
    """Format a decimal string as EUR with thousands separator.

    Returns:
        Formatted string like ``"€ 1,234.56"`` or ``"—"`` when *amount* is
        ``None`` or not parseable.
    """
    if amount is None:
        return "—"
    try:
        return f"€ {float(amount):,.2f}"
    except (ValueError, TypeError):
        return str(amount)


def _render_salary_table(levels: list[dict[str, Any]]) -> str:
    """Render a markdown table of base salaries per level.

    Returns:
        Markdown table string, or empty string when *levels* is empty.
    """
    rows = []
    for lvl in sorted(levels, key=lambda item: item.get("order", 99), reverse=True):
        code = lvl.get("code", "?")
        desc = lvl.get("description") or ""
        periods = lvl.get("base_salary", {}).get("periods", [])
        amount = _latest_value(periods)
        eff_from = _latest_date(periods)
        rows.append(f"| `{code}` | {desc} | {_fmt_eur(amount)} | {eff_from or '—'} |")
    if not rows:
        return ""
    header = "| Livello | Descrizione | Minimo al mese | Dal |\n|---|---|---:|:---:|"
    return header + "\n" + "\n".join(rows)


def _render_sources(sources: list[dict[str, Any]]) -> str:
    """Render a sources table with links.

    Returns:
        Markdown table string.
    """
    if not sources:
        return "_Nessuna fonte registrata._"
    rows = ["| Documento | Tipo | Data | Collegamento |", "|---|---|---|---|"]
    for src in sources:
        title = src.get("title") or src.get("document_id", "—")
        kind = src.get("kind", "—")
        pub = src.get("published_on") or src.get("agreement_date") or "—"
        url = str(src.get("url") or "")
        # Only a public HTTP address is a link: a local file name or the
        # "unavailable" placeholder is not reachable from the site.
        public = url.startswith(("http://", "https://"))
        link = f"[↗]({url})" if public else "non disponibile"
        rows.append(f"| {title} | {kind} | {pub} | {link} |")
    return "\n".join(rows)


def _group_notes(notes: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Group coverage notes by kind.

    Returns:
        Mapping of note kind to list of text strings.
    """
    groups: dict[str, list[str]] = {}
    for note in notes:
        kind = note.get("kind", "info")
        groups.setdefault(kind, []).append(note.get("text", ""))
    return groups


def _header_section(data: dict[str, Any], ccnl_id: str) -> list[str]:
    """Build the page header: title, metadata card, back link, signatories.

    Returns:
        List of markdown lines.
    """
    meta = data.get("meta", {})
    ruleset = data.get("ruleset", {})
    sources = meta.get("sources") or []

    name = meta.get("name", ccnl_id)
    cnel = meta.get("cnel_code", "—")
    sector = meta.get("sector", "—")
    tax_sector = meta.get("tax_sector", "—")
    family = (meta.get("family") or {}).get("id", "—")
    workers = workers_text(meta.get("workers_estimate"))
    agreement_date = (
        meta.get("agreement_date")
        or (sources[0].get("published_on") if sources else None)
        or "—"
    )
    ruleset_version = ruleset.get("version") or ruleset.get("id") or "—"
    verification = data.get("verification", {})
    readiness = verification.get("readiness", "draft")
    signatories = meta.get("signatories") or []

    lines: list[str] = [
        f"# Registro tecnico: {name}",
        "",
        "| | |",
        "|---|---|",
        f"| **Codice CNEL** | `{cnel}` |",
        f"| **Settore** | {sector} |",
        f"| **Famiglia** | `{family}` |",
        f"| **Settore fiscale** | `{tax_sector}` |",
        f"| **Ultimo rinnovo** | {agreement_date} |",
        f"| **Lavoratori** | {workers} |",
        f"| **Versione delle regole** | `{ruleset_version}` |",
        f"| **Verifica** | {READINESS.get(readiness, readiness)} |",
        f"| **Clausole con risposta** | {clauses_modelled(ccnl_id)} |",
        "",
        f"[← Scheda del contratto](../{ccnl_id}.md)",
        "",
    ]
    if signatories:
        lines.extend(['??? note "Firmatari"'])
        lines.extend([f"    - {sig}" for sig in signatories])
        lines.append("")
    return lines


def _latest_salary_tranche(levels: list[dict[str, Any]]) -> str:
    """Return the latest salary tranche start date across all levels.

    Returns:
        ISO-8601 date string, or '—' when no tranche is recorded.
    """
    starts: list[str] = []
    for level in levels:
        bs = level.get("base_salary") or {}
        periods = bs.get("periods", []) if isinstance(bs, dict) else []
        starts.extend(p["valid_from"] for p in periods if p.get("valid_from"))
    return max(starts) if starts else "—"


@functools.cache
def _rule_counts() -> dict[str, dict[str, int]]:
    """Return the payable rules of each data file by provenance status.

    Returns:
        :func:`scripts.provenance.rules.count_by_file` of the bundle.
    """
    return count_by_file(inventory())


def _provenance_cell(ccnl_id: str) -> str:
    """Return the payable rules of a contract file by provenance status.

    Returns:
        ``verified / derived / assumed / missing`` counts, ``—`` when the
        file holds no payable rule.
    """
    counts = _rule_counts().get(f"agreement/{ccnl_id}.json")
    if not counts:
        return "—"
    return " / ".join(f"{counts[status]} {status}" for status in STATUSES)


def _coverage_lines(cells: CoverageCells) -> list[str]:
    """Build the coverage table of the core payroll path and the limits.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    return [
        "## Copertura",
        "",
        (
            "Dal registro delle capacità del motore. Le funzioni che dipendono da"
            " un evento e quelle fuori dai dati di ingresso sono uguali per tutti"
            " i contratti: vedi la [matrice](../capability-matrix.md)."
        ),
        "",
        IMPLEMENTATION_LEGEND,
        "| | |",
        "|---|---|",
        f"| **Calcolo di base** | {cells.core} |",
        f"| **Limiti di questo contratto** | {cells.limits} |",
        "",
    ]


def _assurance_lines(data: dict[str, Any], ccnl_id: str) -> list[str]:
    """Build the assurance axes, each with what it says.

    The axes are independent: an AI-assisted extraction can feed a
    verified ruleset, and verified rules can sit in a draft.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    verification = data.get("verification", {})
    extraction = data.get("meta", {}).get("extraction") or {}
    method = extraction.get("method") or "—"
    readiness = verification.get("readiness", "draft")
    return [
        "## Affidabilità",
        "",
        "| Aspetto | Valore | Cosa dice |",
        "|---|---|---|",
        (
            f"| **Metodo di lettura** | {EXTRACTION_BADGE.get(method, method)}"
            " | Come gli importi sono stati letti dalle fonti |"
        ),
        (
            f"| **Provenienza delle regole** | {_provenance_cell(ccnl_id)}"
            " | Regole che muovono importi, per tipo di prova"
            " ([stati](../../trust/provenance.md#provenance-status)) |"
        ),
        (
            f"| **Verifica** | {READINESS.get(readiness, readiness)}"
            " | Chi ha controllato gli importi; una bozza non si paga"
            " in modalità `operational`"
            " ([livelli](../../trust/what-is-verified.md#the-three-levels)) |"
        ),
        "",
    ]


def _freshness_lines(
    verification: dict[str, Any],
    meta: dict[str, Any],
    levels: list[dict[str, Any]],
) -> list[str]:
    """Build the freshness table.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    reviews = verification.get("reviews") or []
    last_reviewed = reviews[-1]["date"] if reviews else "—"
    sources = meta.get("sources") or []
    agreement_date = (
        meta.get("agreement_date")
        or (sources[0].get("published_on") if sources else None)
        or "—"
    )
    return [
        "## Aggiornamento",
        "",
        "| | |",
        "|---|---|",
        f"| **Ultimo rinnovo** | {agreement_date} |",
        f"| **Ultimo controllo** | {last_reviewed} |",
        f"| **Ultimo aumento noto** | {_latest_salary_tranche(levels)} |",
        "",
    ]


def _findings(review: dict[str, Any]) -> list[str]:
    """Return the findings of a review followed by its closed divergences.

    Returns:
        One entry per finding, then one per divergence with its decision.
    """
    divergences = [
        f"Divergenza ({d['decision']}): {d['subject']} Causa: {d['cause']}"
        for d in review.get("divergences") or ()
    ]
    return [*(review.get("findings") or ()), *divergences]


def _review_lines(verification: dict[str, Any]) -> list[str]:
    """Render a compact review table and one detail block per review.

    Returns:
        Markdown lines for the history.
    """
    reviews = verification.get("reviews") or []
    if not reviews:
        return ["## Storia dei controlli", "", "Nessun controllo registrato.", ""]
    lines = [
        "## Storia dei controlli",
        "",
        "| Data | Chi ha controllato | Esito |",
        "|---|---|---|",
        *[
            f"| {review['date']} | {review['reviewer']} "
            f"({review['reviewer_kind']}) | {review['outcome']} |"
            for review in reviews
        ],
        "",
    ]
    for review in reviews:
        lines.extend([
            f'??? note "Controllo {review["date"]}: {review["reviewer"]}"',
            f"    **Ambito:** {review['scope']}",
            "",
        ])
        findings = _findings(review)
        lines.extend(f"    - {finding.strip()}" for finding in findings)
        if not findings:
            lines.append("    Nessuna osservazione.")
        lines.append("")
    return lines


def _simplification_summary(notes: list[dict[str, Any]]) -> list[str]:
    """Summarise the simplification and missing-feature note counts.

    Returns:
        List of markdown lines, ending with a blank line.
    """
    simplifications = sum(1 for n in notes if n.get("kind") == "simplification")
    missing = sum(1 for n in notes if n.get("kind") == "missing")
    return [
        (
            f"Semplificazioni documentate: {simplifications}. Funzioni mancanti:"
            f" {missing}. Vedi le [note di questo contratto](#semplificazioni-note);"
            " per i limiti di tutto il motore guarda il"
            " [risultato](../../trust/reading-a-result.md#model-limitations)."
        ),
        "",
    ]


def _coverage_section(
    cells: CoverageCells,
    data: dict[str, Any],
    ccnl_id: str,
) -> list[str]:
    """Build coverage, assurance and freshness.

    Returns:
        List of markdown lines.
    """
    meta = data.get("meta", {})
    notes = data.get("coverage", {}).get("notes") or []
    return [
        *_coverage_lines(cells),
        *_simplification_summary(notes),
        *_assurance_lines(data, ccnl_id),
        *_freshness_lines(data.get("verification", {}), meta, data.get("levels", [])),
        *_review_lines(data.get("verification", {})),
    ]


def _info_notes_lines(notes_by_kind: dict[str, list[str]]) -> list[str]:
    """Render the collapsed coverage-notes block.

    Returns:
        List of markdown lines, or empty list when there are no info notes.
    """
    info_notes = notes_by_kind.get("info", []) + notes_by_kind.get("source", [])
    if not info_notes:
        return []
    lines: list[str] = ['??? note "Note di copertura"']
    for text in info_notes:
        lines.extend([f"    {sub.rstrip()}" for sub in text.splitlines()])
        lines.append("    ")
    lines.append("")
    return lines


def _body_sections(data: dict[str, Any], ccnl: CCNL) -> list[str]:
    """Build salary, simplifications, sources, notes.

    Returns:
        List of markdown lines.
    """
    levels = data.get("levels", [])
    sources = data.get("meta", {}).get("sources") or []
    notes_by_kind = _group_notes(data.get("coverage", {}).get("notes") or [])

    lines: list[str] = []

    salary_table = _render_salary_table(levels) if levels else ""
    if salary_table:
        lines.extend([
            "## Minimi con descrizione",
            "",
            "Ultimo minimo noto di ogni livello, lordo e mensile.",
            "",
            salary_table,
            "",
        ])

    lines.extend(limitation_lines(ccnl))

    if sources:
        lines.extend(["## Fonti", "", _render_sources(sources), ""])

    lines.extend(_info_notes_lines(notes_by_kind))

    return lines


def _tail_section(ccnl_id: str, root: Path) -> list[str]:
    """Build the link to the contract file and the optional usage example.

    Returns:
        List of markdown lines.
    """
    url = REPOSITORY_FILE_URL.format(ccnl_id=ccnl_id)
    lines: list[str] = [
        "## Dati",
        "",
        (f"Il file da cui nasce questa pagina: [`agreement/{ccnl_id}.json`]({url})."),
        "",
    ]
    example_path = f"docs/examples/agreement/{ccnl_id}/example.py"
    if (root / example_path).exists():
        lines.extend([
            "## Esempio in Python",
            "",
            "```python",
            f'--8<-- "{example_path}"',
            "```",
            "",
        ])
    return lines


def register_page(data: dict[str, Any], ccnl_id: str, root: Path = ROOT) -> str:
    """Return the technical register of a contract.

    Args:
        data: The contract file.
        ccnl_id: Its id, the name of the page.
        root: Repository root, used to find the committed usage example.

    Returns:
        Full markdown content as a string.
    """
    lines: list[str] = []
    lines.extend(_header_section(data, ccnl_id))
    catalog = load_capability_catalog(latest_catalog_year())
    ccnl = CCNL.model_validate(data)
    cells = coverage_cells(catalog, ccnl)
    lines.extend(_coverage_section(cells, data, ccnl_id))
    lines.extend(_body_sections(data, ccnl))
    lines.extend(_tail_section(ccnl_id, root))

    return "\n".join(lines)
