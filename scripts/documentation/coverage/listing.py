"""The list of every contract a reader starts from, in Italian.

One table, the contracts with most workers first.  What the engine computes
for each, and from which evidence, is in the technical register
(:func:`scripts.documentation.coverage.loaders.render_register_index`).
"""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from italian_payroll_engine.provenance.ruleset.models import RulesetReadiness
from scripts.documentation.contract_page.italian import cell, month
from scripts.documentation.coverage.loaders import WORKERS_NOTE, auto_header
from scripts.documentation.workers.rules import workers_text

if TYPE_CHECKING:
    from scripts.documentation.coverage.loaders import CCNLCoverageRow, CoverageReport

#: State of the verification, short for a narrow column.
_STATE = {
    RulesetReadiness.DRAFT: "📝&nbsp;Bozza",
    RulesetReadiness.AI_VERIFIED: "🤖&nbsp;AI",
    RulesetReadiness.HUMAN_VERIFIED: "🧑&nbsp;Persona",
}

_PAGE = """\
# Elenco dei contratti

**{count} contratti: {human} verificati da una persona, {ai} verificati da AI, \
{draft} in bozza.**

Cerca il tuo CCNL per nome o per codice CNEL: sulla busta paga trovi il nome e, a \
volte, il codice. Più contratti possono avere lo stesso codice. In cima ci sono i \
contratti con più lavoratori.

{table}

## Come si legge la tabella

- **Clausole:** quante clausole che toccano la paga hanno una risposta, su quante \
ne abbiamo trovate nel testo. `130 su 130` vuol dire che per ognuna sappiamo se \
cambia la busta paga e come. Non vuol dire che una persona le ha controllate.
- 📝 **Bozza:** gli importi ci sono, ma manca il secondo controllo. Usala solo per \
farti un'idea.
- 🤖 **AI:** un'altra AI ha confrontato gli importi con il testo firmato.
- 🧑 **Persona:** una persona ha ricontrollato gli stessi importi.

Leggi anche [quanto fidarti del risultato](../start/how-far-to-trust-it.md).

Per chi sviluppa: [registro tecnico](register/index.md) e \
[matrice delle funzioni](capability-matrix.md).
{notes}"""


def _row(row: CCNLCoverageRow) -> str:
    return (
        f"| [{cell(row.name)}]({row.ccnl_id}.md)"
        f" | {cell(row.cnel_code)}"
        f" | {workers_text(row.workers_estimate)}"
        f" | {month(row.renewed)} | {row.clauses} | {_STATE[row.readiness]} |"
    )


def render_contracts_index(report: CoverageReport) -> str:
    """Return the page with the state of every contract.

    Returns:
        Markdown of ``docs/contracts/index.md``.
    """
    tiers = Counter(row.readiness for row in report.ccnl_rows)
    table = [
        (
            "| Contratto | Codice CNEL | Lavoratori[^1] | Ultimo rinnovo | Clausole"
            " | Verifica |"
        ),
        "|---|---|---:|---|---:|---|",
        *(_row(row) for row in report.ccnl_rows),
    ]
    page = _PAGE.format(
        count=len(report.ccnl_rows),
        human=tiers[RulesetReadiness.HUMAN_VERIFIED],
        ai=tiers[RulesetReadiness.AI_VERIFIED],
        draft=tiers[RulesetReadiness.DRAFT],
        table="\n".join(table),
        notes=WORKERS_NOTE,
    )
    return f"{auto_header(report)}\n{page}"
