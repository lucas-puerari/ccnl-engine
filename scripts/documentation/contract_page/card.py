"""The card of a contract: what a worker looks for, in Italian.

Open on the page: minimum by level, seniority raises, monthly payments, ferie,
expiry and the links to the demo.  Apprentices, the clauses by topic and the
rest are closed blocks that the reader opens by their title.  What serves who
maintains the data is in the technical register of the contract
(:mod:`scripts.documentation.contract_page.register`).
"""

from __future__ import annotations

from typing import Any

from scripts.documentation.contract_page.clauses import clause_lines
from scripts.documentation.contract_page.italian import READINESS, collapsed, day
from scripts.documentation.contract_page.pay import (
    apprentice_lines,
    minimum_lines,
    minimum_notes,
    seniority_lines,
)
from scripts.documentation.contract_page.terms import (
    expiry_lines,
    leave_lines,
    monthly_lines,
)
from scripts.documentation.coverage.loaders import clauses_modelled
from scripts.documentation.limitation.generate import CLOSURE_LABELS
from scripts.documentation.workers.rules import workers_text

__all__ = ["card_page"]


def _notice(readiness: str) -> list[str]:
    """Return the warning of a draft.

    Returns:
        Markdown lines; none for a contract that passed a second check.
    """
    if readiness != "draft":
        return []
    return [
        '!!! warning "Bozza"',
        "    Gli importi non hanno ancora superato un secondo controllo.",
        "",
    ]


def _facts(data: dict[str, Any], ccnl_id: str) -> list[str]:
    meta = data["meta"]
    verification = data.get("verification") or {}
    readiness = verification.get("readiness", "draft")
    reviews = verification.get("reviews") or []
    rows = [
        ("Lavoratori", workers_text(meta.get("workers_estimate"))),
        ("Codice CNEL", str(meta.get("cnel_code") or "-")),
        ("Ultimo rinnovo", day(meta.get("agreement_date"))),
        (
            "Verifica",
            f"[{READINESS[readiness]}](../start/how-far-to-trust-it.md)",
        ),
        ("Clausole con risposta", clauses_modelled(ccnl_id)),
        ("Ultimo controllo", day(reviews[-1]["date"]) if reviews else "nessuno"),
    ]
    first, *others = (f"| **{label}** | {value} |" for label, value in rows)
    return [first.replace("**", ""), "|---|---|", *others, ""]


def _closed_limits(data: dict[str, Any], ccnl_id: str) -> list[str]:
    """List closed contract limits and link to their closure notes.

    Returns:
        The lines of the closed limits, empty without any.
    """
    notes = data.get("coverage", {}).get("notes", [])
    limits = [note.get("limitation") or {} for note in notes]
    rows = [
        f"- `{limit['variant']}`: {CLOSURE_LABELS[limit['resolved_by']]}"
        for limit in limits
        if limit.get("status") == "resolved"
    ]
    if not rows:
        return []
    return collapsed(
        "Casi limite del calcolo già chiusi",
        [
            *rows,
            "",
            (
                "[Note di chiusura nel registro tecnico]"
                f"(register/{ccnl_id}.md#voci-chiuse)."
            ),
        ],
    )


def _seniority(parameters: dict[str, Any]) -> list[str]:
    """Return the seniority raises, or say that the page has none.

    Returns:
        Markdown lines, from the section heading to a blank line.
    """
    return seniority_lines(parameters) or [
        "## Scatti di anzianità",
        "",
        "Gli importi degli scatti non sono nei dati di questa pagina.",
        "",
    ]


def card_page(data: dict[str, Any], ccnl_id: str) -> str:
    """Return the public page of a contract.

    Args:
        data: The contract file.
        ccnl_id: Its id, the name of the page.

    Returns:
        The page in Markdown.
    """
    meta = data["meta"]
    readiness = (data.get("verification") or {}).get("readiness", "draft")
    documents = {
        source["document_id"]: str(source.get("url") or "")
        for source in meta.get("sources") or ()
    }
    reviews = (data.get("verification") or {}).get("reviews") or [{}]
    checked = reviews[-1].get("date") or "9999-12-31"
    lines = [
        f"# {meta['name']}",
        "",
        *_notice(readiness),
        *_facts(data, ccnl_id),
        *minimum_lines(data),
        *_seniority(data["parameters"]),
        *monthly_lines(data["parameters"]),
        *leave_lines(data["work_rules"], checked),
        *expiry_lines(meta, reviews[-1].get("date")),
        (
            "[Controlla la tua busta paga](../../demo/payslip.html) ·"
            " [Simula un anno](../../demo/simulator.html)"
        ),
        "",
        *clause_lines(ccnl_id, documents),
        *apprentice_lines(data.get("apprenticeship") or []),
        *minimum_notes(data),
        *_closed_limits(data, ccnl_id),
        *collapsed(
            "Fonti, controlli e altri contratti",
            [
                (
                    f"- [Registro tecnico](register/{ccnl_id}.md): fonti, controlli"
                    " e limiti."
                ),
                "- [Tutti i contratti](index.md)",
            ],
        ),
    ]
    return "\n".join(lines)
