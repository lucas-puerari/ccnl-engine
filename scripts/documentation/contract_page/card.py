"""The card of a contract: what a worker looks for, in Italian.

Minimum by level first, then seniority raises, apprentices and the clauses
by topic.  What serves who maintains the data is in the technical register
of the contract (:mod:`scripts.documentation.contract_page.register`).
"""

from __future__ import annotations

from typing import Any

from scripts.documentation.contract_page.clauses import clause_lines
from scripts.documentation.contract_page.italian import READINESS, day
from scripts.documentation.contract_page.pay import (
    apprentice_lines,
    minimum_lines,
    seniority_lines,
)
from scripts.documentation.coverage.loaders import clauses_modelled
from scripts.documentation.workers.rules import workers_text

__all__ = ["card_page"]


def _notice(readiness: str) -> list[str]:
    reviewed = "" if readiness == "human_verified" else ", non rivisto da una persona"
    lines = [
        (
            f"*Testo scritto con l'aiuto dell'intelligenza artificiale{reviewed}."
            " Può contenere errori: verifica sulla fonte indicata.*"
        ),
        "",
    ]
    if readiness == "draft":
        lines.extend([
            '!!! warning "Bozza"',
            "    Gli importi non hanno ancora superato un secondo controllo.",
            "",
        ])
    return lines


def _facts(data: dict[str, Any], ccnl_id: str) -> list[str]:
    meta = data["meta"]
    verification = data.get("verification") or {}
    readiness = verification.get("readiness", "draft")
    reviews = verification.get("reviews") or []
    expiry = (meta.get("validity") or {}).get("valid_until")
    rows = [
        ("Lavoratori", workers_text(meta.get("workers_estimate"))),
        ("Codice CNEL", str(meta.get("cnel_code") or "-")),
        ("Ultimo rinnovo", day(meta.get("agreement_date"))),
        *([("Scadenza", day(expiry))] if expiry else []),
        (
            "Verifica",
            f"[{READINESS[readiness]}](../start/how-far-to-trust-it.md)",
        ),
        ("Clausole con risposta", clauses_modelled(ccnl_id)),
        ("Ultimo controllo", day(reviews[-1]["date"]) if reviews else "nessuno"),
    ]
    first, *others = (f"| **{label}** | {value} |" for label, value in rows)
    return [first.replace("**", ""), "|---|---|", *others, ""]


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
    lines = [
        f"# {meta['name']}",
        "",
        *_notice(readiness),
        *_facts(data, ccnl_id),
        *minimum_lines(data),
        (
            "[Controlla la tua busta paga](../../demo/payslip.html) ·"
            " [Simula un anno](../../demo/simulator.html)"
        ),
        "",
        *seniority_lines(data["parameters"]),
        *apprentice_lines(data.get("apprenticeship") or []),
        *clause_lines(ccnl_id, documents),
        "## Per saperne di più",
        "",
        f"- [Registro tecnico](register/{ccnl_id}.md): fonti, controlli e limiti.",
        "- [Tutti i contratti](index.md)",
        "",
    ]
    return "\n".join(lines)
